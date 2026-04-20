# Language supplement: Node.js / TypeScript

> Read this file before analyzing any Node.js or TypeScript source files. It supplements
> the generic sub-guides with Node.js-specific detection signals and canonical examples.

---

## Runtime version detection

Check in order, stop at first match:

1. `.node-version` — `nodenv` or `fnm` managed
2. `.nvmrc` — `nvm` managed
3. `engines.node` field in `package.json`
4. Only if the repo declares no Node version: `node -v`, and mark the result `[inferred from local environment]`

---

## Entry points

### NestJS

```typescript
// PATTERN: NestJS bootstrap
async function bootstrap() {
  const app = await NestFactory.create(AppModule);
  app.setGlobalPrefix('api/v1');
  await app.listen(3000);
}
bootstrap();
```

- `*.module.ts` files define module boundaries (`@Module({ imports, controllers, providers })`)
- `*.controller.ts` files with `@Controller('path')` define route groups
- `@EventPattern('topic')` or `@MessagePattern('cmd')` — async microservice consumers
- `@Cron('0 * * * *')` in a service with `@Injectable()` — scheduled jobs

### Express

- `app.use()` and `app.listen()` in entry file (`src/app.ts`, `src/server.ts`, `src/index.ts`)
- Route files: `router.get(...)`, `router.post(...)` mounted via `app.use('/path', router)`
- Middleware: `app.use((req, res, next) => ...)` — applied globally or per-router

### Fastify

- `fastify()` instance + `fastify.register(plugin, options)` for route grouping
- `fastify.listen({ port: 3000 })` to start
- Plugins declared with `fp()` (fastify-plugin) for scope control

---

## Persistence / layer model

Node.js projects vary by ORM choice:

**TypeORM** — entity + repository pattern (closest to Java JPA):
```typescript
// PATTERN: TypeORM entity
@Entity('orders')
export class OrderEntity {
  @PrimaryGeneratedColumn('uuid')
  id: string;

  @Column({ type: 'enum', enum: OrderStatus })
  status: OrderStatus;
}

// Repository injection in NestJS
constructor(
  @InjectRepository(OrderEntity)
  private readonly orderRepo: Repository<OrderEntity>,
) {}
```

**Prisma** — schema-first, query-builder style:
```typescript
// schema.prisma defines all models
// Generated client used directly — no entity class in source
const order = await this.prisma.order.create({
  data: { status: 'PENDING', customerId },
});
```
- `schema.prisma` at repo root or `prisma/schema.prisma`
- Generated client in `node_modules/@prisma/client` — do not edit
- `prisma migrate dev` creates migrations; `prisma generate` regenerates client

**Knex** — raw query builder, no ORM:
```typescript
const orders = await knex('orders').where('status', 'PENDING').select('*');
```
- No entity classes; result rows typed manually or with a type annotation
- Migrations in `migrations/` directory

---

## Validation and transformation

**NestJS stack (class-transformer + class-validator):**
```typescript
// PATTERN: Request DTO with class-validator
export class CreateOrderDto {
  @IsUUID()
  customerId: string;

  @IsEnum(OrderStatus)
  status: OrderStatus;
}
// Applied via global ValidationPipe in main.ts
app.useGlobalPipes(new ValidationPipe({ transform: true }));
```

**zod (framework-agnostic, common in Express/Fastify):**
```typescript
const CreateOrderSchema = z.object({
  customerId: z.string().uuid(),
  status: z.nativeEnum(OrderStatus),
});
type CreateOrderDto = z.infer<typeof CreateOrderSchema>;
```

Check `main.ts` for `ValidationPipe` (class-validator) or route handlers for `.parse()`/
`.safeParse()` calls (zod).

---

## Testing conventions

- Test files: `*.test.ts` (Jest convention) or `*.spec.ts` (NestJS convention, also Jest)
- Both naming conventions are used in Node.js — check the project to confirm
- Configuration: `jest.config.ts` or `jest` field in `package.json`

```typescript
// PATTERN: Jest mock
jest.mock('../services/order.service');
const mockService = jest.mocked(OrderService);
mockService.prototype.create.mockResolvedValue(mockOrder);

// PATTERN: MSW for HTTP mocking
import { rest } from 'msw';
import { setupServer } from 'msw/node';
const server = setupServer(
  rest.get('/api/inventory/:sku', (req, res, ctx) => res(ctx.json({ qty: 10 })))
);
```

- **NestJS testing**: `Test.createTestingModule({ ... })` in `*.spec.ts` files
- Integration tests: may use `supertest` for HTTP assertions against a real app instance
- Database tests: Testcontainers (`@testcontainers/postgresql`) or a shared test DB

---

## TypeScript conventions

**tsconfig paths (barrel imports):**
```json
// tsconfig.json
{ "paths": { "@app/*": ["src/*"], "@shared/*": ["libs/shared/src/*"] } }
```
Check `tsconfig.json` for path aliases — `@app/`, `@shared/`, `@libs/` are common. Agents
must use these aliases rather than deep relative paths.

**Barrel index files:**
- `index.ts` files re-export from a directory to form a public API
- Check the project's convention: some ban barrels (circular import risk), others require them
- NestJS projects: `index.ts` in each module directory is standard

**Strict mode implications:**
- `"strict": true` in tsconfig: all properties must be initialized, no implicit `any`
- `strictNullChecks`: `undefined` must be handled explicitly

**Build patterns:**
- `ts-node` / `ts-node-dev`: run TypeScript directly in development (no compile step)
- `tsc`: compile to `dist/` for production; check `outDir` in tsconfig
- `esbuild` / `swc`: fast compilation; check `build` script in `package.json`

---

## Workspaces and module boundaries

**npm/pnpm workspaces:**
- `package.json` with `"workspaces": ["packages/*"]` or `pnpm-workspace.yaml`
- Each workspace member has its own `package.json`; imports use workspace package names

**Nx module boundaries:**
- `nx.json` + `project.json` per project
- `@nrwl/eslint-plugin-nx` enforces `depConstraints` in `.eslintrc.json`
- Tags defined in `project.json` control which projects may import which

---

## Key detection signals summary

| Signal | What to look for |
|--------|-----------------|
| NestJS | `@nestjs/core` in `package.json`; `*.module.ts`, `*.controller.ts`, `*.service.ts` |
| Express | `express` in `package.json`; `app.use()`, `router.get()` patterns |
| Fastify | `fastify` in `package.json`; `fastify.register()` pattern |
| TypeORM | `typeorm` in `package.json`; `@Entity`, `@Column` decorators |
| Prisma | `@prisma/client` in `package.json`; `schema.prisma` file |
| Knex | `knex` in `package.json`; `migrations/` directory |
| class-validator | `class-validator` in `package.json`; `@IsString()`, `@IsUUID()` on DTOs |
| zod | `zod` in `package.json`; `z.object(...)`, `.parse(...)`, `.safeParse(...)` |
| Nx | `nx.json` at repo root |
| pnpm workspaces | `pnpm-workspace.yaml` at repo root |
