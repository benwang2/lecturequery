# lecturequery Frontend

React + TypeScript frontend for the lecturequery project.

## Tech Stack

- **React** 18 - UI library
- **TypeScript** - Type-safe JavaScript
- **Tailwind CSS** - Utility-first CSS framework
- **Headless UI** - Unstyled, accessible components
- **Bun** - Fast package manager & runtime
- **esbuild** - Fast JavaScript bundler
- **ESLint** - Code linting
- **Prettier** - Code formatting

## Development

### Setup

```bash
# Install dependencies (using bun)
bun install

# Or with npm/yarn
npm install
# or
yarn install
```

### Commands

```bash
# Development server (watch mode with esbuild)
bun run dev

# Production build
bun run build

# Linting
bun run lint
bun run lint:fix

# Formatting
bun run format
bun run format:check
```

### Project Structure

```
frontend/
├── src/
│   ├── index.tsx       # React entry point
│   ├── index.css       # Global styles with Tailwind
│   └── App.tsx         # Root component
├── dist/               # Built output (generated)
├── index.html          # HTML template
├── package.json        # Dependencies & scripts
├── tsconfig.json       # TypeScript configuration
├── .eslintrc.json      # ESLint rules
└── .prettierrc.json    # Prettier formatting rules
```

## Notes

- Bun is the recommended package manager for this project
- esbuild is configured for fast development and production builds
- TypeScript strict mode is enabled
- ESLint and Prettier are pre-configured to work together
