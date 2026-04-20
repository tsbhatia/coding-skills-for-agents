# Language supplement: Ruby

Read this file when `TECH_STACK = ruby`. It provides Ruby-specific detection signals,
entry-point patterns, and layer models for use in Phases 1–5.

---

## Runtime version detection

| Signal | Where to look |
|--------|--------------|
| `.ruby-version` | Repo root — single line with the exact version (e.g., `3.3.0`) |
| `Gemfile` ruby declaration | `ruby '~> 3.2'` or `ruby '3.3.0'` line |
| `.tool-versions` | `ruby 3.3.0` line (asdf) |
| `Gemfile.lock` `RUBY VERSION` block | Fallback if no explicit declaration |

Record the minimum required version as declared by the project (prefer `.ruby-version` or
the `ruby` constraint in `Gemfile`). Granularity: `major.minor` (e.g., `3.2`, `3.3`).
Activation command: `rbenv local <version>` or `rvm use <version>` — adapt to the version
manager evidenced in the repo (`.rbenv-version`, `.rvm` directory, `Gemfile` `rvm` hint).

---

## Entry point detection

| Type | Signal |
|------|--------|
| **Rails HTTP** | `config/routes.rb` → `routes.draw do`; controllers inherit `ApplicationController`; `config.ru` starts Rack |
| **Sinatra HTTP** | `require 'sinatra'`; `get '/'`, `post '/'` route blocks; `Sinatra::Application.run!` or `run Sinatra::Application` in `config.ru` |
| **Rack app** | `config.ru` with `run` or `map`; `use` for middleware |
| **Background job (Sidekiq)** | Classes including `Sidekiq::Worker`; `perform` method; `sidekiq.yml` for queue config |
| **Background job (Resque)** | Classes with `@queue` class variable; `perform` class method |
| **Scheduled job (Whenever)** | `config/schedule.rb` — cron-style schedule definitions |
| **Rake task** | `lib/tasks/*.rake` or `Rakefile`; `task :name => :environment do` |
| **CLI (Thor)** | Classes inheriting `Thor`; `desc` + `method_option` + method name |
| **CLI (OptionParser)** | `OptionParser.new` + `opts.on(...)` in a script under `bin/` or `exe/` |

---

## Framework conventions

### Rails

**Layer model (standard MVC):**
- `app/controllers/` — HTTP entry points; inherit `ApplicationController`
- `app/models/` — ActiveRecord models; represent DB tables; contain validations and associations
- `app/services/` — service objects for business logic not belonging in models or controllers (common convention, not enforced by Rails)
- `app/jobs/` — ActiveJob classes; background work
- `app/mailers/` — ActionMailer classes; email sending
- `app/serializers/` — serialization layer (ActiveModelSerializers, Fast JSONAPI, or custom)
- `config/routes.rb` — URL → controller#action mapping; source of all HTTP entry points
- `db/schema.rb` or `db/structure.sql` — canonical DB schema (auto-generated; never edit manually)
- `db/migrate/` — migrations; use `rails db:migrate` to apply

**Dependency detection signals:**
- `Gemfile` — canonical dependency list; check for `rails`, `sidekiq`, `resque`, `devise`, `pundit`, `cancancan`, `rspec-rails`, `factory_bot_rails`
- `config/application.rb` — framework configuration; required gems; middleware stack
- `config/environments/` — per-environment overrides (`development.rb`, `production.rb`, `test.rb`)
- `config/initializers/` — third-party gem setup; run at boot

**Key conventions to detect:**
- Routing style: RESTful resources (`resources :users`) vs. explicit route declarations
- Auth gem: Devise (session/token), JWT (stateless), custom
- Authorization: Pundit (policy objects in `app/policies/`) vs. CanCanCan (`Ability` class)
- ORM: ActiveRecord (default) vs. Sequel vs. ROM
- Testing: RSpec (most common; `spec/`) vs. Minitest (`test/`)
- Background jobs: Sidekiq vs. Resque vs. ActiveJob with a backend
- API mode: `rails new --api` produces `ApplicationController < ActionController::API` (no views/assets)

### Sinatra

- Routes defined inline in the application file or mounted via `Sinatra::Base` subclasses
- No built-in ORM — look for `Sequel`, `ActiveRecord` (standalone), or `DataMapper` in `Gemfile`
- No built-in test helpers — look for `rack-test` in `Gemfile`

---

## Persistence layer

| Signal | Technology |
|--------|-----------|
| `ActiveRecord::Base` in models | ActiveRecord (Rails ORM); schema in `db/schema.rb` |
| `Sequel::Model` | Sequel ORM |
| `ROM::Relation` | ROM (Ruby Object Mapper) |
| `Mongoid::Document` | MongoDB via Mongoid |
| Direct `PG::Connection` or `pg` gem without ORM | Raw SQL via pg gem |
| `redis` gem + `.set`/`.get` calls | Redis key-value store |

**Migration tool:** Rails uses `db/migrate/` with `ActiveRecord::Migration`. Check whether
`db/schema.rb` or `db/structure.sql` is checked in — `schema.rb` is the default (Ruby DSL);
`structure.sql` signals SQL-native features (stored procedures, custom types, extensions).

---

## Testing conventions

| Signal | Technology |
|--------|-----------|
| `spec/` directory, `spec_helper.rb`, `rails_helper.rb` | RSpec |
| `test/` directory, `*_test.rb` files, `Minitest::Test` | Minitest |
| `factory_bot` or `factory_girl` in `Gemfile` | FactoryBot for test fixtures |
| `fixtures/` directory under `test/` | Rails fixtures (YAML) |
| `webmock` in `Gemfile` | HTTP stub library |
| `vcr` in `Gemfile` | HTTP cassette recording |
| `database_cleaner` in `Gemfile` | DB state cleanup between tests |

**RSpec conventions to detect:**
- `describe` / `context` / `it` block structure
- `subject`, `let`, `let!` for setup
- `before` / `after` hooks
- `expect(...).to` vs. `should` syntax (prefer `expect` in modern code)
- Shared examples: `shared_examples_for` in `spec/support/shared_examples/`
- Custom matchers: `spec/support/matchers/`

---

## Async / background job patterns

| Pattern | Detection |
|---------|-----------|
| Sidekiq worker | `include Sidekiq::Worker`; `perform(args)` method; `YourWorker.perform_async(args)` at call site |
| ActiveJob | `class YourJob < ApplicationJob`; `perform(args)` method; `YourJob.perform_later(args)` at call site |
| Scheduled (Whenever) | `config/schedule.rb`; `every 1.day do ... end` blocks |
| Concurrent Ruby | `Concurrent::Future`, `Concurrent::Async`, `Concurrent::ScheduledTask` |

---

## Error handling conventions

- Rescue blocks: `rescue StandardError => e` is the broad catch; `rescue SpecificError` is preferred
- Rails exception handling: `rescue_from ExceptionClass, with: :handler_method` in controllers
- Custom exception hierarchy: check `app/errors/` or `lib/errors/` for base exception classes
- HTTP error responses: `render json: { error: e.message }, status: :unprocessable_entity` or
  a shared concern/module for error formatting
- `raise` vs. `fail`: both are valid Ruby; `raise` is more common in library code

---

## Code organisation signals

| Convention | What to look for |
|-----------|-----------------|
| Feature-based (modular Rails) | Subdirectories under `app/` grouping controller + model + service by feature |
| Layer-based (classic Rails) | Flat `app/controllers/`, `app/models/`, `app/services/` |
| Engines | `engines/` directory with `isolate_namespace` in each engine's module |
| Concerns | `app/controllers/concerns/` and `app/models/concerns/` — mixins for shared behavior |
| Service objects | `app/services/` — POROs (plain Ruby objects) named `*Service` or `*Command` |
| Form objects | `app/forms/` — objects encapsulating form validation logic |
| Presenters / decorators | `app/presenters/` or `app/decorators/` — view-layer wrappers (often Draper gem) |
| Value objects | `app/value_objects/` or inline classes wrapping primitives |
