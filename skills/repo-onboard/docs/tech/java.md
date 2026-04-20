# Language supplement: Java / Spring Boot

> Read this file before analyzing any Java/Spring Boot source files. It supplements the
> generic sub-guides with Java-specific detection signals and canonical examples.

---

## Runtime version detection

Check in order, stop at first match:

1. `.java-version`
2. `.tool-versions`
3. `<java.version>` in `pom.xml`
4. `sourceCompatibility` / `targetCompatibility` in `build.gradle` or `build.gradle.kts`
5. Only if the repo declares no Java version: `sdk current java`, `/usr/libexec/java_home -V 2>&1`, or `java -version 2>&1`, and mark the result `[inferred from local environment]`

If SDKMAN is present (`.sdkman/` in `$HOME`) and the repo uses it, record the activation command:
`sdk use java <version>`.

---

## Entry points

| Signal | What it means |
|--------|---------------|
| `@SpringBootApplication` + `public static void main()` | Application bootstrap class |
| `@RestController` / `@Controller` | HTTP route group entry point |
| `@KafkaListener(topics = "...")` | Async Kafka consumer |
| `@RabbitListener(queues = "...")` | Async RabbitMQ consumer |
| `@SqsListener(value = "...")` | Async AWS SQS consumer |
| `@Scheduled(cron = "...")` | Background scheduled job; check for `@ShedLock` (cluster exclusivity) |
| `BatchJobLauncher.run()` or `@Bean Job` in `@Configuration` | Spring Batch entry point |
| `application.yml` → `server.port` | HTTP port declaration |

For async and scheduled entry points, always check whether `@ShedLock` or an equivalent
distributed lock is applied — undocumented cluster-exclusivity is a common landmine.

---

## Persistence / layer model

Spring Boot codebases typically use a **4-layer type model**:

```
HTTP Request
    │
    ▼
Request DTO (e.g., CreateOrderRequest)
    │  @Valid — validated at controller boundary
    ▼
Domain object (e.g., Order) — pure business logic, no JPA annotations
    │  Mapper (MapStruct, manual, or ModelMapper)
    ▼
JPA Entity (e.g., OrderEntity) — @Entity, @Table, @Column
    │  Spring Data JPA repository
    ▼
Database (PostgreSQL, MySQL, etc.)
    │
    ▼
Entity → Response DTO (e.g., OrderResponse) — excludes sensitive fields
```

- **MapStruct** (`@Mapper(componentModel = "spring")`) is the current standard for
  mapping between layers in most Spring Boot projects. Look for `*Mapper.java` interfaces.
- **ModelMapper** and **Dozer** are legacy mapping libraries — if found, treat as LEGACY.
- `@Transactional` is almost always on the service layer method. Key attributes to check:
  - `propagation` (default `REQUIRED`): inherits or starts a transaction
  - `readOnly = true`: optimization hint for read-only flows
  - `isolation`: typically `READ_COMMITTED`; note any deviations

---

## Spring Data JPA repository pattern

```java
// PATTERN: Spring Data JPA repository
public interface OrderRepository extends JpaRepository<OrderEntity, UUID> {
    Optional<OrderEntity> findByExternalId(String externalId);
    List<OrderEntity> findByStatusAndCreatedAtBefore(OrderStatus status, Instant cutoff);
}
// Queries are auto-derived from method names. Custom JPQL uses @Query.
```

Custom queries:
- `@Query("SELECT o FROM OrderEntity o WHERE ...")` — JPQL (entity names, not table names)
- `@Query(value = "SELECT * FROM orders WHERE ...", nativeQuery = true)` — raw SQL

---

## Spring Security filter chain

Authentication is typically enforced via a `SecurityFilterChain` bean or `WebSecurityConfigurerAdapter` (legacy):

- `@PreAuthorize("hasRole('ADMIN')")` — method-level authorization (most common)
- `antMatchers(...)` / `requestMatchers(...)` — URL-level authorization in the filter chain
- Custom `OncePerRequestFilter` subclass — look for JWT extraction and `SecurityContextHolder` population
- The unprotected endpoint pattern: `.permitAll()` in the security config or absence of `@PreAuthorize`

---

## Observability wiring

- **Micrometer** (`io.micrometer:micrometer-core`): `MeterRegistry` injected into services;
  `Counter`, `Timer`, `Gauge` — look for `meterRegistry.counter(...)` call sites
- **OpenTelemetry / Spring Sleuth**: automatic trace propagation via `B3` or `W3C traceparent`
  headers; `traceId` and `spanId` injected into MDC automatically
- **Structured logging**: check `logstash-logback-encoder` or `logback-spring.xml` for JSON format
- MDC fields typically set in a filter: look for `MDC.put("traceId", ...)` or `MDC.put("userId", ...)`

---

## Database migrations

- **Flyway** (`org.flywaydb:flyway-core`): migration files in `src/main/resources/db/migration/`;
  naming convention `V{version}__{description}.sql` (double underscore). Auto-runs on startup.
- **Liquibase** (`org.liquibase:liquibase-core`): `changelog` file declared in
  `application.yml` (`spring.liquibase.change-log`); supports XML, YAML, SQL formats.
- Neither ORM-managed schema nor Hibernate `ddl-auto=create` should be used in production —
  check `spring.jpa.hibernate.ddl-auto` in `application.yml`.

---

## Module boundary enforcement

- **ArchUnit** (`com.tngtech.archunit`): unit tests that assert architectural rules
  (e.g., "controllers may not access repositories directly"). Look for `ArchRuleDefinition`
  in test files named `*ArchTest.java` or `*ArchitectureTest.java`.
- **Maven multi-module**: reactor build order is determined by `<modules>` declarations in
  parent `pom.xml`. `mvn install -pl <module> -am` builds only the specified module and
  its dependencies. Module dependency cycles are build errors.

---

## Key detection signals summary

| Signal | What to look for |
|--------|-----------------|
| Spring Boot version | `spring-boot-starter-parent` version in `pom.xml` or `build.gradle` |
| Java version | `<java.version>` in `pom.xml` or `sourceCompatibility` in `build.gradle` |
| MapStruct present | `org.mapstruct:mapstruct` dependency + `*Mapper.java` interfaces |
| Spring Security | `spring-boot-starter-security` dependency + `SecurityFilterChain` or `WebSecurityConfigurerAdapter` |
| Flyway | `flyway-core` dependency + `db/migration/V*.sql` files |
| Liquibase | `liquibase-core` dependency + `changelog` config in `application.yml` |
| Kafka | `spring-kafka` dependency + `@KafkaListener` annotations |
| Batch | `spring-batch-core` dependency + `BatchJobLauncher`, `@EnableBatchProcessing` |
| Testcontainers | `testcontainers` dependency + `@Testcontainers`, `@Container` in test files |
