#!/usr/bin/env python3
"""
Full-Stack Scaffolder for Monorepo Applications

Generates complete monorepo or multi-repo full-stack applications with Turborepo/Nx,
Next.js frontend, NestJS/Express backend, Prisma database, and comprehensive tooling.

Usage:
    python fullstack_scaffolder.py <project-path> --monorepo turborepo
    python fullstack_scaffolder.py <project-path> --backend nestjs --frontend nextjs
    python fullstack_scaffolder.py <project-path> --auth nextauth --oauth google,github
    python fullstack_scaffolder.py <project-path> --realtime socketio
    python fullstack_scaffolder.py <project-path> --api graphql --codegen
    python fullstack_scaffolder.py <project-path> --context-file .claude/engineering-context.json --json

For Claude Code integration, this script coordinates with:
- Write tool: Create all project files and configurations
- Bash tool: Initialize package managers and run setup commands
"""

import argparse
import json
import os
import sys
from pathlib import Path
from typing import Dict, List, Optional, Any


class FullStackScaffolder:
    """Generate complete monorepo or multi-repo full-stack applications."""

    FRAMEWORK_VERSIONS = {
        'react': '19.0.0',
        'next': '15.0.0',
        'typescript': '5.3.0',
        'nestjs': '10.3.0',
        'express': '4.18.0',
        'fastapi': '0.104.0',
        'prisma': '5.7.0',
        'turborepo': '1.11.0',
        'nx': '17.2.0',
        'pnpm': '8.12.0',
        'socket-io': '4.6.0',
        'next-auth': '4.24.0',
        'zod': '3.22.0',
    }

    MONOREPO_TOOLS = {
        'turborepo': 'High-performance build system for JavaScript/TypeScript monorepos',
        'nx': 'Smart, extensible build framework with advanced caching',
    }

    BACKEND_FRAMEWORKS = {
        'nestjs': 'Progressive Node.js framework for scalable server-side applications',
        'express': 'Fast, unopinionated, minimalist web framework for Node.js',
        'fastapi': 'Modern, fast (high-performance) Python web framework',
    }

    def __init__(
        self,
        project_path: str,
        context_file: Optional[str] = None,
        fetch_latest: bool = False,
        verbose: bool = False
    ):
        self.project_path = Path(project_path).resolve()
        self.context_file = context_file
        self.fetch_latest = fetch_latest
        self.verbose = verbose
        self.context = self._load_context()
        self.versions = self._get_framework_versions()

    def _load_context(self) -> Dict:
        """Load context from orchestrator if available."""
        if self.context_file and os.path.exists(self.context_file):
            with open(self.context_file, 'r') as f:
                return json.load(f)
        return {}

    def _get_framework_versions(self) -> Dict[str, str]:
        """Get framework versions (with Context7 integration in production)."""
        versions = self.FRAMEWORK_VERSIONS.copy()

        if self.fetch_latest:
            # In production: Query Context7 MCP server for latest versions
            # versions['turborepo'] = context7.get_library_docs('/vercel/turbo')
            if self.verbose:
                print("ℹ️  Context7 integration: Would fetch latest versions here")

        return versions

    def scaffold_monorepo(
        self,
        monorepo_tool: str,
        backend_framework: str,
        frontend_framework: str,
        database_type: str,
        auth_provider: Optional[str] = None,
        realtime_protocol: Optional[str] = None,
        api_style: str = 'rest',
        testing_frameworks: Optional[List[str]] = None
    ) -> Dict[str, List[str]]:
        """Generate complete monorepo structure."""

        if self.verbose:
            print(f"🏗️  Scaffolding {monorepo_tool} monorepo...")
            print(f"   Backend: {backend_framework}")
            print(f"   Frontend: {frontend_framework}")
            print(f"   Database: {database_type}")

        files = {}

        # Root configuration files
        files['root'] = self._generate_root_configs(monorepo_tool)

        # Frontend application
        files['frontend'] = self._generate_frontend_app(
            frontend_framework,
            auth_provider,
            realtime_protocol
        )

        # Backend application
        files['backend'] = self._generate_backend_app(
            backend_framework,
            database_type,
            api_style,
            auth_provider,
            realtime_protocol
        )

        # Shared packages
        files['shared'] = self._generate_shared_packages()

        # Docker configuration
        files['docker'] = self._generate_docker_configs()

        # CI/CD configuration
        files['cicd'] = self._generate_cicd_configs()

        # Documentation
        files['docs'] = self._generate_documentation(
            monorepo_tool,
            backend_framework,
            frontend_framework
        )

        return files

    def _generate_root_configs(self, monorepo_tool: str) -> List[str]:
        """Generate root-level configuration files."""
        configs = {}

        # Root package.json
        configs['package.json'] = json.dumps({
            "name": self.project_path.name,
            "version": "0.1.0",
            "private": True,
            "workspaces": [
                "apps/*",
                "packages/*"
            ],
            "scripts": {
                "dev": f"{'turbo' if monorepo_tool == 'turborepo' else 'nx'} run dev",
                "build": f"{'turbo' if monorepo_tool == 'turborepo' else 'nx'} run build",
                "test": f"{'turbo' if monorepo_tool == 'turborepo' else 'nx'} run test",
                "lint": f"{'turbo' if monorepo_tool == 'turborepo' else 'nx'} run lint",
                "type-check": f"{'turbo' if monorepo_tool == 'turborepo' else 'nx'} run type-check",
                "clean": f"{'turbo' if monorepo_tool == 'turborepo' else 'nx'} run clean",
                "db:migrate": "pnpm --filter backend db:migrate",
                "db:studio": "pnpm --filter backend db:studio",
                "db:seed": "pnpm --filter backend db:seed"
            },
            "devDependencies": {
                f"{'turbo' if monorepo_tool == 'turborepo' else '@nx/workspace'}": f"^{self.versions[monorepo_tool]}",
                "typescript": f"^{self.versions['typescript']}",
                "prettier": "^3.1.0",
                "eslint": "^8.0.0"
            },
            "engines": {
                "node": ">=20.0.0",
                "pnpm": f">={self.versions['pnpm']}"
            },
            "packageManager": f"pnpm@{self.versions['pnpm']}"
        }, indent=2)

        # pnpm workspace configuration
        configs['pnpm-workspace.yaml'] = """packages:
  - 'apps/*'
  - 'packages/*'
"""

        # Turborepo configuration
        if monorepo_tool == 'turborepo':
            configs['turbo.json'] = json.dumps({
                "$schema": "https://turbo.build/schema.json",
                "globalDependencies": ["**/.env.*local"],
                "pipeline": {
                    "build": {
                        "dependsOn": ["^build"],
                        "outputs": [".next/**", "!.next/cache/**", "dist/**"]
                    },
                    "dev": {
                        "cache": False,
                        "persistent": True
                    },
                    "test": {
                        "dependsOn": ["build"],
                        "outputs": ["coverage/**"]
                    },
                    "lint": {
                        "outputs": []
                    },
                    "type-check": {
                        "outputs": []
                    }
                }
            }, indent=2)

        # TypeScript root config
        configs['tsconfig.json'] = json.dumps({
            "compilerOptions": {
                "target": "ES2020",
                "lib": ["ES2020"],
                "module": "commonjs",
                "skipLibCheck": True,
                "strict": True,
                "esModuleInterop": True,
                "forceConsistentCasingInFileNames": True,
                "resolveJsonModule": True,
                "isolatedModules": True
            },
            "exclude": ["node_modules"]
        }, indent=2)

        # .gitignore
        configs['.gitignore'] = """# dependencies
node_modules
.pnp
.pnp.js

# testing
coverage

# production
build
dist
.next
out

# misc
.DS_Store
*.pem
.env*.local

# debug
npm-debug.log*
yarn-debug.log*
yarn-error.log*

# turbo
.turbo
"""

        # .npmrc
        configs['.npmrc'] = """auto-install-peers=true
strict-peer-dependencies=false
"""

        return configs

    def _generate_frontend_app(
        self,
        framework: str,
        auth_provider: Optional[str],
        realtime_protocol: Optional[str]
    ) -> Dict[str, str]:
        """Generate frontend application files."""
        configs = {}

        # Frontend package.json
        dependencies = {
            "react": f"^{self.versions['react']}",
            "react-dom": f"^{self.versions['react']}",
            "next": f"^{self.versions['next']}",
            "@tanstack/react-query": "^5.14.0",
        }

        if auth_provider == 'nextauth':
            dependencies["next-auth"] = f"^{self.versions['next-auth']}"

        if realtime_protocol == 'socketio':
            dependencies["socket.io-client"] = f"^{self.versions['socket-io']}"

        configs['package.json'] = json.dumps({
            "name": "frontend",
            "version": "0.1.0",
            "private": True,
            "scripts": {
                "dev": "next dev",
                "build": "next build",
                "start": "next start",
                "lint": "next lint",
                "type-check": "tsc --noEmit",
                "test": "vitest",
                "test:coverage": "vitest --coverage"
            },
            "dependencies": dependencies,
            "devDependencies": {
                "typescript": f"^{self.versions['typescript']}",
                "@types/react": "^18.2.0",
                "@types/react-dom": "^18.2.0",
                "@types/node": "^20.0.0",
                "tailwindcss": "^3.4.0",
                "postcss": "^8.4.0",
                "autoprefixer": "^10.4.0",
                "eslint": "^8.0.0",
                "eslint-config-next": f"^{self.versions['next']}",
                "vitest": "^1.0.0",
                "@testing-library/react": "^14.1.0"
            }
        }, indent=2)

        # Next.js configuration
        configs['next.config.js'] = """/** @type {import('next').NextConfig} */
const nextConfig = {
  transpilePackages: ['@repo/shared', '@repo/ui'],
  env: {
    NEXT_PUBLIC_API_URL: process.env.NEXT_PUBLIC_API_URL || 'http://localhost:4000',
  },
}

module.exports = nextConfig
"""

        # TypeScript configuration
        configs['tsconfig.json'] = json.dumps({
            "extends": "../../tsconfig.json",
            "compilerOptions": {
                "target": "ES2020",
                "lib": ["dom", "dom.iterable", "esnext"],
                "allowJs": True,
                "skipLibCheck": True,
                "strict": True,
                "noEmit": True,
                "esModuleInterop": True,
                "module": "esnext",
                "moduleResolution": "bundler",
                "resolveJsonModule": True,
                "isolatedModules": True,
                "jsx": "preserve",
                "incremental": True,
                "plugins": [{"name": "next"}],
                "paths": {
                    "@/*": ["./src/*"],
                    "@repo/*": ["../../packages/*"]
                }
            },
            "include": ["next-env.d.ts", "**/*.ts", "**/*.tsx", ".next/types/**/*.ts"],
            "exclude": ["node_modules"]
        }, indent=2)

        # Root layout
        configs['src/app/layout.tsx'] = f"""import type {{ Metadata }} from 'next'
import {{ Inter }} from 'next/font/google'
import './globals.css'
{'from "next-auth/react"' if auth_provider == 'nextauth' else ''}

const inter = Inter({{ subsets: ['latin'] }})

export const metadata: Metadata = {{
  title: '{self.project_path.name}',
  description: 'Full-stack application',
}}

export default function RootLayout({{
  children,
}}: {{
  children: React.ReactNode
}}) {{
  return (
    <html lang="en">
      <body className={{inter.className}}>
        {children}
      </body>
    </html>
  )
}}
"""

        # Home page
        configs['src/app/page.tsx'] = """export default function Home() {
  return (
    <main className="flex min-h-screen flex-col items-center justify-center p-24">
      <h1 className="text-4xl font-bold">Welcome to Full-Stack App</h1>
      <p className="mt-4 text-lg text-gray-600">
        Built with Next.js, NestJS, and Prisma
      </p>
    </main>
  )
}
"""

        # Global CSS
        configs['src/app/globals.css'] = """@tailwind base;
@tailwind components;
@tailwind utilities;
"""

        # Tailwind configuration
        configs['tailwind.config.ts'] = """import type { Config } from 'tailwindcss'

const config: Config = {
  content: [
    './src/pages/**/*.{js,ts,jsx,tsx,mdx}',
    './src/components/**/*.{js,ts,jsx,tsx,mdx}',
    './src/app/**/*.{js,ts,jsx,tsx,mdx}',
  ],
  theme: {
    extend: {},
  },
  plugins: [],
}
export default config
"""

        # .env.example
        configs['.env.example'] = f"""NEXT_PUBLIC_API_URL=http://localhost:4000
{f'NEXTAUTH_URL=http://localhost:3000' if auth_provider == 'nextauth' else ''}
{f'NEXTAUTH_SECRET=your-secret-key' if auth_provider == 'nextauth' else ''}
"""

        return configs

    def _generate_backend_app(
        self,
        framework: str,
        database_type: str,
        api_style: str,
        auth_provider: Optional[str],
        realtime_protocol: Optional[str]
    ) -> Dict[str, str]:
        """Generate backend application files."""
        configs = {}

        if framework == 'nestjs':
            # NestJS package.json
            dependencies = {
                "@nestjs/common": "^10.3.0",
                "@nestjs/core": "^10.3.0",
                "@nestjs/platform-express": "^10.3.0",
                "@prisma/client": f"^{self.versions['prisma']}",
                "zod": f"^{self.versions['zod']}",
            }

            if realtime_protocol == 'socketio':
                dependencies["@nestjs/websockets"] = "^10.3.0"
                dependencies["@nestjs/platform-socket.io"] = "^10.3.0"
                dependencies["socket.io"] = f"^{self.versions['socket-io']}"

            configs['package.json'] = json.dumps({
                "name": "backend",
                "version": "0.1.0",
                "private": True,
                "scripts": {
                    "dev": "nest start --watch",
                    "build": "nest build",
                    "start": "node dist/main",
                    "lint": "eslint \"{src,apps,libs,test}/**/*.ts\"",
                    "test": "jest",
                    "test:coverage": "jest --coverage",
                    "db:migrate": "prisma migrate dev",
                    "db:studio": "prisma studio",
                    "db:seed": "ts-node prisma/seed.ts"
                },
                "dependencies": dependencies,
                "devDependencies": {
                    "@nestjs/cli": "^10.3.0",
                    "@nestjs/schematics": "^10.1.0",
                    "@nestjs/testing": "^10.3.0",
                    "typescript": f"^{self.versions['typescript']}",
                    "@types/node": "^20.0.0",
                    "prisma": f"^{self.versions['prisma']}",
                    "ts-node": "^10.9.0",
                    "jest": "^29.7.0",
                    "@types/jest": "^29.5.0",
                    "ts-jest": "^29.1.0"
                }
            }, indent=2)

            # NestJS main.ts
            configs['src/main.ts'] = """import { NestFactory } from '@nestjs/core';
import { AppModule } from './app.module';
import { ValidationPipe } from '@nestjs/common';

async function bootstrap() {
  const app = await NestFactory.create(AppModule);

  // Enable validation
  app.useGlobalPipes(new ValidationPipe({ whitelist: true, transform: true }));

  // Enable CORS
  app.enableCors({
    origin: process.env.ALLOWED_ORIGINS?.split(',') || ['http://localhost:3000'],
    credentials: true,
  });

  const port = process.env.PORT || 4000;
  await app.listen(port);
  console.log(`✅ Backend API running on port ${port}`);
}
bootstrap();
"""

            # App module
            configs['src/app.module.ts'] = """import { Module } from '@nestjs/common';
import { ConfigModule } from '@nestjs/config';
import { PrismaModule } from './common/prisma/prisma.module';

@Module({
  imports: [
    ConfigModule.forRoot({ isGlobal: true }),
    PrismaModule,
  ],
})
export class AppModule {}
"""

            # Prisma module
            configs['src/common/prisma/prisma.module.ts'] = """import { Module, Global } from '@nestjs/common';
import { PrismaService } from './prisma.service';

@Global()
@Module({
  providers: [PrismaService],
  exports: [PrismaService],
})
export class PrismaModule {}
"""

            # Prisma service
            configs['src/common/prisma/prisma.service.ts'] = """import { Injectable, OnModuleInit, OnModuleDestroy } from '@nestjs/common';
import { PrismaClient } from '@prisma/client';

@Injectable()
export class PrismaService extends PrismaClient implements OnModuleInit, OnModuleDestroy {
  async onModuleInit() {
    await this.$connect();
  }

  async onModuleDestroy() {
    await this.$disconnect();
  }
}
"""

        # Prisma schema
        configs['prisma/schema.prisma'] = f"""generator client {{
  provider = "prisma-client-js"
}}

datasource db {{
  provider = "{database_type}"
  url      = env("DATABASE_URL")
}}

model User {{
  id        String   @id @default(uuid())
  email     String   @unique
  name      String?
  createdAt DateTime @default(now())
  updatedAt DateTime @updatedAt

  @@map("users")
}}
"""

        # .env.example
        db_url = f"postgresql://user:password@localhost:5432/{self.project_path.name}" if database_type == 'postgresql' else f"mongodb://localhost:27017/{self.project_path.name}"
        configs['.env.example'] = f"""DATABASE_URL="{db_url}"
PORT=4000
ALLOWED_ORIGINS=http://localhost:3000
{f'JWT_SECRET=your-jwt-secret' if auth_provider else ''}
"""

        # TypeScript configuration
        configs['tsconfig.json'] = json.dumps({
            "extends": "../../tsconfig.json",
            "compilerOptions": {
                "module": "commonjs",
                "declaration": True,
                "removeComments": True,
                "emitDecoratorMetadata": True,
                "experimentalDecorators": True,
                "allowSyntheticDefaultImports": True,
                "target": "ES2021",
                "sourceMap": True,
                "outDir": "./dist",
                "baseUrl": "./",
                "incremental": True,
                "skipLibCheck": True,
                "strictNullChecks": False,
                "noImplicitAny": False,
                "strictBindCallApply": False,
                "forceConsistentCasingInFileNames": False,
                "noFallthroughCasesInSwitch": False,
                "paths": {
                    "@repo/*": ["../../packages/*"]
                }
            }
        }, indent=2)

        return configs

    def _generate_shared_packages(self) -> Dict[str, str]:
        """Generate shared packages for code reuse."""
        configs = {}

        # Shared types package
        configs['shared/package.json'] = json.dumps({
            "name": "@repo/shared",
            "version": "0.1.0",
            "main": "./index.ts",
            "types": "./index.ts",
            "dependencies": {
                "zod": f"^{self.versions['zod']}"
            }
        }, indent=2)

        configs['shared/types/index.ts'] = """export * from './common';
"""

        configs['shared/types/common.ts'] = """export interface ApiResponse<T = any> {
  data: T;
  message?: string;
  error?: string;
}

export interface PaginatedResponse<T> extends ApiResponse<T[]> {
  total: number;
  page: number;
  limit: number;
}
"""

        # UI component library package
        configs['ui/package.json'] = json.dumps({
            "name": "@repo/ui",
            "version": "0.1.0",
            "main": "./index.tsx",
            "types": "./index.tsx",
            "dependencies": {
                "react": f"^{self.versions['react']}",
            },
            "devDependencies": {
                "@types/react": "^18.2.0",
                "typescript": f"^{self.versions['typescript']}"
            }
        }, indent=2)

        configs['ui/components/Button.tsx'] = """interface ButtonProps extends React.ButtonHTMLAttributes<HTMLButtonElement> {
  variant?: 'primary' | 'secondary';
}

export function Button({ variant = 'primary', ...props }: ButtonProps) {
  const baseClasses = 'px-4 py-2 rounded font-medium transition-colors';
  const variantClasses = variant === 'primary'
    ? 'bg-blue-500 text-white hover:bg-blue-600'
    : 'bg-gray-200 text-gray-800 hover:bg-gray-300';

  return <button className={`${baseClasses} ${variantClasses}`} {...props} />;
}
"""

        configs['ui/index.tsx'] = """export { Button } from './components/Button';
"""

        return configs

    def _generate_docker_configs(self) -> Dict[str, str]:
        """Generate Docker and docker-compose configuration."""
        configs = {}

        # docker-compose.yml
        configs['docker-compose.yml'] = """version: '3.8'

services:
  db:
    image: postgres:16.1-alpine
    environment:
      POSTGRES_USER: user
      POSTGRES_PASSWORD: password
      POSTGRES_DB: ${DB_NAME:-app}
    ports:
      - '5432:5432'
    volumes:
      - postgres_data:/var/lib/postgresql/data

  backend:
    build:
      context: .
      dockerfile: docker/backend.Dockerfile
    ports:
      - '4000:4000'
    environment:
      DATABASE_URL: postgresql://user:password@db:5432/app
      PORT: 4000
    depends_on:
      - db

  frontend:
    build:
      context: .
      dockerfile: docker/frontend.Dockerfile
    ports:
      - '3000:3000'
    environment:
      NEXT_PUBLIC_API_URL: http://backend:4000
    depends_on:
      - backend

volumes:
  postgres_data:
"""

        # Backend Dockerfile
        configs['docker/backend.Dockerfile'] = """FROM node:20-alpine AS base

# Install dependencies only when needed
FROM base AS deps
RUN corepack enable pnpm
WORKDIR /app
COPY package.json pnpm-lock.yaml pnpm-workspace.yaml ./
COPY apps/backend/package.json ./apps/backend/
COPY packages/shared/package.json ./packages/shared/
RUN pnpm install --frozen-lockfile

# Build the backend
FROM base AS builder
RUN corepack enable pnpm
WORKDIR /app
COPY --from=deps /app/node_modules ./node_modules
COPY . .
RUN pnpm --filter backend build

# Production image
FROM base AS runner
WORKDIR /app
ENV NODE_ENV production
RUN addgroup --system --gid 1001 nodejs
RUN adduser --system --uid 1001 nestjs
COPY --from=builder --chown=nestjs:nodejs /app/apps/backend/dist ./dist
COPY --from=builder --chown=nestjs:nodejs /app/apps/backend/package.json ./
COPY --from=builder /app/node_modules ./node_modules
USER nestjs
EXPOSE 4000
CMD ["node", "dist/main"]
"""

        # Frontend Dockerfile
        configs['docker/frontend.Dockerfile'] = """FROM node:20-alpine AS base

# Install dependencies
FROM base AS deps
RUN corepack enable pnpm
WORKDIR /app
COPY package.json pnpm-lock.yaml pnpm-workspace.yaml ./
COPY apps/frontend/package.json ./apps/frontend/
RUN pnpm install --frozen-lockfile

# Build the frontend
FROM base AS builder
RUN corepack enable pnpm
WORKDIR /app
COPY --from=deps /app/node_modules ./node_modules
COPY . .
RUN pnpm --filter frontend build

# Production image
FROM base AS runner
WORKDIR /app
ENV NODE_ENV production
RUN addgroup --system --gid 1001 nodejs
RUN adduser --system --uid 1001 nextjs
COPY --from=builder /app/apps/frontend/public ./apps/frontend/public
COPY --from=builder --chown=nextjs:nodejs /app/apps/frontend/.next/standalone ./
COPY --from=builder --chown=nextjs:nodejs /app/apps/frontend/.next/static ./apps/frontend/.next/static
USER nextjs
EXPOSE 3000
CMD ["node", "apps/frontend/server.js"]
"""

        return configs

    def _generate_cicd_configs(self) -> Dict[str, str]:
        """Generate CI/CD configuration files."""
        configs = {}

        # GitHub Actions workflow
        configs['.github/workflows/ci.yml'] = """name: CI

on:
  push:
    branches: [main, develop]
  pull_request:
    branches: [main, develop]

jobs:
  test:
    runs-on: ubuntu-latest

    services:
      postgres:
        image: postgres:16.1
        env:
          POSTGRES_PASSWORD: password
          POSTGRES_DB: test
        options: >-
          --health-cmd pg_isready
          --health-interval 10s
          --health-timeout 5s
          --health-retries 5
        ports:
          - 5432:5432

    steps:
      - uses: actions/checkout@v3

      - uses: pnpm/action-setup@v2
        with:
          version: 8

      - uses: actions/setup-node@v3
        with:
          node-version: 20
          cache: 'pnpm'

      - name: Install dependencies
        run: pnpm install

      - name: Lint
        run: pnpm lint

      - name: Type check
        run: pnpm type-check

      - name: Test
        run: pnpm test
        env:
          DATABASE_URL: postgresql://postgres:password@localhost:5432/test

      - name: Build
        run: pnpm build
"""

        return configs

    def _generate_documentation(
        self,
        monorepo_tool: str,
        backend_framework: str,
        frontend_framework: str
    ) -> Dict[str, str]:
        """Generate project documentation."""
        configs = {}

        # Main README
        configs['README.md'] = f"""# {self.project_path.name}

Full-stack monorepo application built with modern technologies.

## Tech Stack

- **Monorepo**: {monorepo_tool.capitalize()}
- **Frontend**: {frontend_framework.capitalize()} {self.versions[frontend_framework]}
- **Backend**: {backend_framework.capitalize()} {self.versions.get(backend_framework, 'latest')}
- **Database**: PostgreSQL with Prisma ORM
- **Package Manager**: pnpm

## Project Structure

```
{self.project_path.name}/
├── apps/
│   ├── frontend/          # Next.js application
│   └── backend/           # NestJS API
├── packages/
│   ├── shared/            # Shared types and utilities
│   └── ui/                # Shared UI components
├── docker/                # Docker configurations
└── .github/workflows/     # CI/CD pipelines
```

## Getting Started

### Prerequisites

- Node.js 20.x or later
- pnpm 8.x or later
- Docker (for database)

### Installation

```bash
# Install dependencies
pnpm install

# Copy environment variables
cp apps/backend/.env.example apps/backend/.env
cp apps/frontend/.env.example apps/frontend/.env

# Start database
docker-compose up -d db

# Run database migrations
pnpm db:migrate

# Start development servers
pnpm dev
```

### Development

```bash
# Start all apps in development mode
pnpm dev

# Build all apps
pnpm build

# Run tests
pnpm test

# Lint code
pnpm lint

# Type check
pnpm type-check
```

## License

MIT
"""

        return configs

    def save_monorepo(self, files: Dict[str, Dict[str, str]]) -> Dict[str, List[str]]:
        """Save all monorepo files to disk."""
        saved_files = {category: [] for category in files.keys()}

        for category, file_dict in files.items():
            for file_path, content in file_dict.items():
                full_path = self.project_path / file_path

                # Determine directory based on category
                if category == 'frontend':
                    full_path = self.project_path / 'apps' / 'frontend' / file_path
                elif category == 'backend':
                    full_path = self.project_path / 'apps' / 'backend' / file_path
                elif category == 'shared':
                    full_path = self.project_path / 'packages' / 'shared' / file_path.replace('shared/', '')
                elif category == 'docker':
                    full_path = self.project_path / file_path
                elif category == 'cicd':
                    full_path = self.project_path / file_path
                elif category == 'docs':
                    full_path = self.project_path / file_path

                # Create parent directories
                full_path.parent.mkdir(parents=True, exist_ok=True)

                # Write file
                # In production: Use Claude Code Write tool
                with open(full_path, 'w') as f:
                    f.write(content)

                saved_files[category].append(str(full_path))

                if self.verbose:
                    print(f"✅ Created: {full_path}")

        return saved_files

    def update_context(self, monorepo_info: Dict) -> None:
        """Update context file with monorepo information."""
        if not self.context_file:
            return

        context = self.context.copy()

        if 'fullstack_implementation' not in context:
            context['fullstack_implementation'] = {}

        context['fullstack_implementation']['monorepo'] = monorepo_info

        # In production: Use Claude Code Write tool
        with open(self.context_file, 'w') as f:
            json.dump(context, f, indent=2)

        if self.verbose:
            print(f"📝 Updated context: {self.context_file}")


def main():
    parser = argparse.ArgumentParser(
        description='Generate complete full-stack monorepo',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  # Generate Turborepo monorepo
  python fullstack_scaffolder.py ./my-app --monorepo turborepo

  # With specific frameworks
  python fullstack_scaffolder.py ./my-app --backend nestjs --frontend nextjs

  # With authentication
  python fullstack_scaffolder.py ./my-app --auth nextauth --oauth google,github

  # With real-time features
  python fullstack_scaffolder.py ./my-app --realtime socketio

  # Full setup
  python fullstack_scaffolder.py ./my-app --monorepo turborepo --backend nestjs --frontend nextjs --database postgres --auth nextauth --realtime socketio

  # For orchestrator integration
  python fullstack_scaffolder.py ./my-app --context-file .claude/engineering-context.json --json
        """
    )

    parser.add_argument('project_path', help='Path to create project')
    parser.add_argument('--monorepo', choices=list(FullStackScaffolder.MONOREPO_TOOLS.keys()), default='turborepo')
    parser.add_argument('--backend', choices=list(FullStackScaffolder.BACKEND_FRAMEWORKS.keys()), default='nestjs')
    parser.add_argument('--frontend', choices=['nextjs'], default='nextjs')
    parser.add_argument('--database', choices=['postgres', 'mongodb'], default='postgres')
    parser.add_argument('--auth', choices=['nextauth', 'none'], help='Authentication provider')
    parser.add_argument('--oauth', help='OAuth providers (comma-separated)')
    parser.add_argument('--realtime', choices=['socketio', 'sse', 'none'], help='Real-time protocol')
    parser.add_argument('--api', choices=['rest', 'graphql', 'trpc'], default='rest')
    parser.add_argument('--testing', help='Testing frameworks (comma-separated)')
    parser.add_argument('--use-latest', action='store_true', help='Fetch latest versions from Context7')
    parser.add_argument('--context-file', help='Context file for orchestrator integration')
    parser.add_argument('--json', action='store_true', help='Output JSON for orchestrator')
    parser.add_argument('--verbose', action='store_true', help='Verbose output')

    args = parser.parse_args()

    scaffolder = FullStackScaffolder(
        project_path=args.project_path,
        context_file=args.context_file,
        fetch_latest=args.use_latest,
        verbose=args.verbose
    )

    # Parse testing frameworks
    testing = args.testing.split(',') if args.testing else []

    # Generate monorepo
    files = scaffolder.scaffold_monorepo(
        monorepo_tool=args.monorepo,
        backend_framework=args.backend,
        frontend_framework=args.frontend,
        database_type=args.database,
        auth_provider=args.auth,
        realtime_protocol=args.realtime,
        api_style=args.api,
        testing_frameworks=testing
    )

    # Save files
    saved_files = scaffolder.save_monorepo(files)

    # Prepare monorepo info
    monorepo_info = {
        'tool': args.monorepo,
        'backend': args.backend,
        'frontend': args.frontend,
        'database': args.database,
        'packages': list(saved_files.keys()),
        'total_files': sum(len(v) for v in saved_files.values())
    }

    # Update context
    if args.context_file:
        scaffolder.update_context(monorepo_info)

    # Output results
    if args.json:
        output = {
            'status': 'success',
            'monorepo': monorepo_info,
            'files_created': monorepo_info['total_files']
        }
        print(json.dumps(output, indent=2))
    else:
        print("\n" + "="*64)
        print("FULL-STACK MONOREPO GENERATED")
        print("="*64)
        print(f"📁 Project: {args.project_path}")
        print(f"⚡ Tool: {args.monorepo}")
        print(f"🎯 Backend: {args.backend}")
        print(f"🎨 Frontend: {args.frontend}")
        print(f"📂 Files created: {monorepo_info['total_files']}")
        print("\n📝 Next steps:")
        print(f"   1. cd {args.project_path}")
        print("   2. pnpm install")
        print("   3. cp apps/backend/.env.example apps/backend/.env")
        print("   4. cp apps/frontend/.env.example apps/frontend/.env")
        print("   5. docker-compose up -d db")
        print("   6. pnpm db:migrate")
        print("   7. pnpm dev")
        print("="*64)


if __name__ == '__main__':
    main()
