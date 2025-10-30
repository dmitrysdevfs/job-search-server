# Node.js Express - Template

Starter template based on Node.js with Express 5.1.0 and modern JavaScript.

## Purpose

This template provides a clean and minimal foundation for backend projects using
Node.js and Express. It includes ESLint and Prettier integration for consistent
code quality and formatting across the team. Designed for collaborative
development, it helps teams start quickly with a unified structure and style.

## Stack

- Node.js (ES Modules)
- Express 5.1.0
- ESLint 9
- Prettier
- Nodemon (development)

## Getting Started

```bash
npm install
cp .env.example .env
npm run dev
```

## Features

- Flat ESLint config (eslint.config.js) with Prettier compatibility
- Prettier configuration (.prettierrc) for consistent code formatting
- ES Modules support with modern JavaScript syntax
- Built-in CORS, cookie parsing, and JSON middleware
- Centralized error handling with proper HTTP status codes
- Health check endpoint for monitoring
- Environment variables support with dotenv
- Development server with hot reload using Nodemon
- Ready for scaling with proper project structure

## API Endpoints

- `GET /api/health` - Health check endpoint
