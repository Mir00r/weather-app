# Coding Standards

## Python (Backend)
- **Formatter**: Ruff (line-length: 100)
- **Type Hints**: Required on all public functions
- **Docstrings**: Google style on modules, classes, public methods
- **Naming**: snake_case for functions/variables, PascalCase for classes
- **Imports**: Sorted by ruff (isort rules)
- **Error Handling**: Custom exception hierarchy, never bare `except`

## TypeScript (Frontend)
- **Strict mode**: Enabled in tsconfig
- **Naming**: camelCase variables, PascalCase components/types
- **Components**: Functional only, named exports
- **Hooks**: `use` prefix convention
- **No `any`**: Use proper types or `unknown`

## General
- No commented-out code in main branches
- Prefer immutability
- Small, focused functions (<30 lines)
- Tests alongside implementation
