#!/usr/bin/env python3
"""
Frontend Scaffolder for Next.js Applications

Generates complete Next.js applications with authentication, API integration, and best practices.
Supports App Router, TypeScript, Tailwind CSS, and modern frontend patterns.

Usage:
    python frontend_scaffolder.py <project-path> --framework nextjs
    python frontend_scaffolder.py <project-path> --framework nextjs --auth nextauth
    python frontend_scaffolder.py <project-path> --api-url http://localhost:3000
    python frontend_scaffolder.py <project-path> --framework nextjs --auth nextauth --state zustand
    python frontend_scaffolder.py <project-path> --context-file .claude/engineering-context.json --json

For Claude Code integration, this script coordinates with:
- Read tool: Read backend API contracts and architecture
- Write tool: Generate Next.js application files
- Bash tool: Initialize npm project and install dependencies
"""

import argparse
import json
import os
import sys
from pathlib import Path
from typing import Dict, List, Optional, Any


class FrontendScaffolder:
    """Generate complete Next.js applications with best practices."""

    FRAMEWORK_VERSIONS = {
        'react': '19.0.0',
        'next': '15.0.0',
        'typescript': '5.3.0',
        'tailwindcss': '3.4.0',
        'next-auth': '4.24.0',
        'zustand': '4.4.0',
        'jotai': '2.6.0',
        'tanstack-query': '5.14.0',
        'vitest': '1.0.0',
        'playwright': '1.40.0',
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
            # versions['next'] = context7.get_library_docs('/vercel/next.js')
            if self.verbose:
                print("ℹ️  Context7 integration: Would fetch latest versions here")

        return versions

    def generate_package_json(
        self,
        framework: str,
        auth: Optional[str],
        state: Optional[str],
        testing: List[str]
    ) -> Dict:
        """Generate package.json with appropriate dependencies."""

        dependencies = {
            "react": f"^{self.versions['react']}",
            "react-dom": f"^{self.versions['react']}",
            "next": f"^{self.versions['next']}",
        }

        dev_dependencies = {
            "typescript": f"^{self.versions['typescript']}",
            "@types/react": "^18.2.0",
            "@types/react-dom": "^18.2.0",
            "@types/node": "^20.0.0",
            "tailwindcss": f"^{self.versions['tailwindcss']}",
            "postcss": "^8.4.0",
            "autoprefixer": "^10.4.0",
            "eslint": "^8.0.0",
            "eslint-config-next": f"^{self.versions['next']}",
        }

        # Add authentication
        if auth == 'nextauth':
            dependencies["next-auth"] = f"^{self.versions['next-auth']}"

        # Add state management
        if state == 'zustand':
            dependencies["zustand"] = f"^{self.versions['zustand']}"
        elif state == 'jotai':
            dependencies["jotai"] = f"^{self.versions['jotai']}"

        # Add API client
        dependencies["@tanstack/react-query"] = f"^{self.versions['tanstack-query']}"

        # Add testing dependencies
        if 'vitest' in testing:
            dev_dependencies["vitest"] = f"^{self.versions['vitest']}"
            dev_dependencies["@testing-library/react"] = "^14.1.0"
            dev_dependencies["@testing-library/jest-dom"] = "^6.1.0"

        if 'playwright' in testing:
            dev_dependencies["@playwright/test"] = f"^{self.versions['playwright']}"

        package_json = {
            "name": self.project_path.name,
            "version": "0.1.0",
            "private": True,
            "scripts": {
                "dev": "next dev",
                "build": "next build",
                "start": "next start",
                "lint": "next lint",
                "type-check": "tsc --noEmit",
                "test": "vitest" if 'vitest' in testing else "echo 'No tests configured'",
                "test:e2e": "playwright test" if 'playwright' in testing else "echo 'No E2E tests configured'",
            },
            "dependencies": dependencies,
            "devDependencies": dev_dependencies,
        }

        return package_json

    def generate_tsconfig(self) -> Dict:
        """Generate tsconfig.json for TypeScript configuration."""
        return {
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
                "plugins": [
                    {
                        "name": "next"
                    }
                ],
                "paths": {
                    "@/*": ["./src/*"]
                }
            },
            "include": ["next-env.d.ts", "**/*.ts", "**/*.tsx", ".next/types/**/*.ts"],
            "exclude": ["node_modules"]
        }

    def generate_tailwind_config(self) -> str:
        """Generate Tailwind CSS configuration."""
        return """import type { Config } from 'tailwindcss'

const config: Config = {
  content: [
    './src/pages/**/*.{js,ts,jsx,tsx,mdx}',
    './src/components/**/*.{js,ts,jsx,tsx,mdx}',
    './src/app/**/*.{js,ts,jsx,tsx,mdx}',
  ],
  theme: {
    extend: {
      colors: {
        primary: {
          50: '#f0f9ff',
          100: '#e0f2fe',
          200: '#bae6fd',
          300: '#7dd3fc',
          400: '#38bdf8',
          500: '#0ea5e9',
          600: '#0284c7',
          700: '#0369a1',
          800: '#075985',
          900: '#0c4a6e',
        },
      },
    },
  },
  plugins: [],
}
export default config
"""

    def generate_root_layout(self, auth: Optional[str]) -> str:
        """Generate root layout.tsx for Next.js App Router."""
        auth_provider = ""
        if auth == 'nextauth':
            auth_provider = """import { SessionProvider } from 'next-auth/react';

"""

        return f"""import type {{ Metadata }} from 'next'
import {{ Inter }} from 'next/font/google'
import './globals.css'
{auth_provider}
const inter = Inter({{ subsets: ['latin'] }})

export const metadata: Metadata = {{
  title: '{self.project_path.name}',
  description: 'Generated by create-next-app',
}}

export default function RootLayout({{
  children,
}}: {{
  children: React.ReactNode
}}) {{
  return (
    <html lang="en">
      <body className={{inter.className}}>
        {('<SessionProvider>' if auth == 'nextauth' else '')}
        {{children}}
        {('</SessionProvider>' if auth == 'nextauth' else '')}
      </body>
    </html>
  )
}}
"""

    def generate_home_page(self) -> str:
        """Generate home page.tsx."""
        return """'use client'

import Link from 'next/link'

export default function Home() {
  return (
    <main className="flex min-h-screen flex-col items-center justify-between p-24">
      <div className="z-10 max-w-5xl w-full items-center justify-between font-mono text-sm lg:flex">
        <h1 className="text-4xl font-bold">
          Welcome to Your Next.js App
        </h1>
      </div>

      <div className="mb-32 grid text-center lg:max-w-5xl lg:w-full lg:mb-0 lg:grid-cols-4 lg:text-left">
        <Link
          href="/dashboard"
          className="group rounded-lg border border-transparent px-5 py-4 transition-colors hover:border-gray-300 hover:bg-gray-100"
        >
          <h2 className="mb-3 text-2xl font-semibold">
            Dashboard{' '}
            <span className="inline-block transition-transform group-hover:translate-x-1 motion-reduce:transform-none">
              →
            </span>
          </h2>
          <p className="m-0 max-w-[30ch] text-sm opacity-50">
            View your personalized dashboard
          </p>
        </Link>

        <Link
          href="/docs"
          className="group rounded-lg border border-transparent px-5 py-4 transition-colors hover:border-gray-300 hover:bg-gray-100"
        >
          <h2 className="mb-3 text-2xl font-semibold">
            Docs{' '}
            <span className="inline-block transition-transform group-hover:translate-x-1 motion-reduce:transform-none">
              →
            </span>
          </h2>
          <p className="m-0 max-w-[30ch] text-sm opacity-50">
            Find in-depth information about features
          </p>
        </Link>
      </div>
    </main>
  )
}
"""

    def generate_dashboard_page(self, auth: Optional[str]) -> str:
        """Generate dashboard page with authentication guard."""
        auth_check = ""
        auth_import = ""

        if auth == 'nextauth':
            auth_import = "import { useSession } from 'next-auth/react';\nimport { redirect } from 'next/navigation';"
            auth_check = """
  const { data: session, status } = useSession();

  if (status === 'loading') {
    return <div className="flex min-h-screen items-center justify-center">Loading...</div>;
  }

  if (!session) {
    redirect('/api/auth/signin');
  }
"""

        return f"""'use client'

{auth_import}

export default function Dashboard() {{
{auth_check}
  return (
    <div className="min-h-screen p-24">
      <div className="max-w-7xl mx-auto">
        <h1 className="text-4xl font-bold mb-8">Dashboard</h1>

        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
          <div className="bg-white p-6 rounded-lg shadow">
            <h2 className="text-xl font-semibold mb-2">Welcome</h2>
            <p className="text-gray-600">
              This is your personalized dashboard.
            </p>
          </div>

          <div className="bg-white p-6 rounded-lg shadow">
            <h2 className="text-xl font-semibold mb-2">Statistics</h2>
            <p className="text-gray-600">
              View your activity statistics here.
            </p>
          </div>

          <div className="bg-white p-6 rounded-lg shadow">
            <h2 className="text-xl font-semibold mb-2">Quick Actions</h2>
            <p className="text-gray-600">
              Access frequently used features.
            </p>
          </div>
        </div>
      </div>
    </div>
  )
}}
"""

    def generate_api_client(self, api_url: Optional[str]) -> str:
        """Generate API client with TanStack Query."""
        base_url = api_url or 'http://localhost:3000'

        return f"""'use client'

import {{ QueryClient, QueryClientProvider, useQuery, useMutation }} from '@tanstack/react-query';

// Initialize QueryClient
export const queryClient = new QueryClient({{
  defaultOptions: {{
    queries: {{
      staleTime: 60 * 1000, // 1 minute
      retry: 1,
    }},
  }},
}});

// API configuration
const API_BASE_URL = process.env.NEXT_PUBLIC_API_URL || '{base_url}';

// Generic fetch wrapper
async function apiFetch<T>(
  endpoint: string,
  options?: RequestInit
): Promise<T> {{
  const response = await fetch(`${{API_BASE_URL}}${{endpoint}}`, {{
    headers: {{
      'Content-Type': 'application/json',
      ...options?.headers,
    }},
    ...options,
  }});

  if (!response.ok) {{
    throw new Error(`API error: ${{response.statusText}}`);
  }}

  return response.json();
}}

// Example API hooks
export function useUsers() {{
  return useQuery({{
    queryKey: ['users'],
    queryFn: () => apiFetch<any[]>('/api/users'),
  }});
}}

export function useUser(id: string) {{
  return useQuery({{
    queryKey: ['users', id],
    queryFn: () => apiFetch<any>(`/api/users/${{id}}`),
    enabled: !!id,
  }});
}}

export function useCreateUser() {{
  return useMutation({{
    mutationFn: (userData: any) =>
      apiFetch('/api/users', {{
        method: 'POST',
        body: JSON.stringify(userData),
      }}),
    onSuccess: () => {{
      queryClient.invalidateQueries({{ queryKey: ['users'] }});
    }},
  }});
}}
"""

    def generate_global_css(self) -> str:
        """Generate global CSS with Tailwind directives."""
        return """@tailwind base;
@tailwind components;
@tailwind utilities;

:root {
  --foreground-rgb: 0, 0, 0;
  --background-start-rgb: 214, 219, 220;
  --background-end-rgb: 255, 255, 255;
}

@media (prefers-color-scheme: dark) {
  :root {
    --foreground-rgb: 255, 255, 255;
    --background-start-rgb: 0, 0, 0;
    --background-end-rgb: 0, 0, 0;
  }
}

body {
  color: rgb(var(--foreground-rgb));
  background: linear-gradient(
      to bottom,
      transparent,
      rgb(var(--background-end-rgb))
    )
    rgb(var(--background-start-rgb));
}
"""

    def generate_env_example(self, api_url: Optional[str], auth: Optional[str]) -> str:
        """Generate .env.example file."""
        env_vars = [
            f"NEXT_PUBLIC_API_URL={api_url or 'http://localhost:3000'}",
        ]

        if auth == 'nextauth':
            env_vars.extend([
                "",
                "# NextAuth.js Configuration",
                "NEXTAUTH_URL=http://localhost:3000",
                "NEXTAUTH_SECRET=your-secret-key-here",
                "",
                "# OAuth Providers (example)",
                "GITHUB_ID=your-github-oauth-app-id",
                "GITHUB_SECRET=your-github-oauth-app-secret",
            ])

        return "\n".join(env_vars) + "\n"

    def generate_readme(
        self,
        framework: str,
        auth: Optional[str],
        state: Optional[str],
        api_url: Optional[str]
    ) -> str:
        """Generate README.md with setup instructions."""
        return f"""# {self.project_path.name}

Next.js application generated with latest best practices.

## Tech Stack

- **Framework:** Next.js {self.versions['next']} (App Router)
- **Language:** TypeScript {self.versions['typescript']}
- **Styling:** Tailwind CSS {self.versions['tailwindcss']}
{f"- **Authentication:** NextAuth.js {self.versions['next-auth']}" if auth == 'nextauth' else ''}
{f"- **State Management:** {state.capitalize()} {self.versions.get(state, 'latest')}" if state and state != 'none' else ''}
- **API Client:** TanStack Query {self.versions['tanstack-query']}

## Getting Started

### Prerequisites

- Node.js 20.x or later
- npm or yarn

### Installation

```bash
# Install dependencies
npm install

# Copy environment variables
cp .env.example .env

# Update .env with your configuration
```

### Development

```bash
# Start development server
npm run dev

# Open http://localhost:3000
```

### Build

```bash
# Build for production
npm run build

# Start production server
npm run start
```

### Testing

```bash
# Run unit tests
npm test

# Run E2E tests
npm run test:e2e

# Type checking
npm run type-check

# Linting
npm run lint
```

## Project Structure

```
{self.project_path.name}/
├── src/
│   ├── app/              # Next.js App Router
│   │   ├── layout.tsx   # Root layout
│   │   ├── page.tsx     # Home page
│   │   └── dashboard/   # Dashboard route
│   ├── components/      # React components
│   │   └── ui/         # UI primitives
│   ├── lib/            # Utilities
│   │   └── api/        # API client
│   └── styles/         # Global styles
├── public/             # Static assets
└── tests/             # Test files
```

## API Integration

{f"Backend API URL: `{api_url}`" if api_url else "Configure API URL in `.env`"}

The application uses TanStack Query for data fetching with built-in caching and optimistic updates.

## Authentication

{f'''NextAuth.js is configured for authentication. Update `.env` with your OAuth providers.

Visit `/api/auth/signin` to sign in.
''' if auth == 'nextauth' else 'Authentication not configured.'}

## Learn More

- [Next.js Documentation](https://nextjs.org/docs)
- [React Documentation](https://react.dev)
- [Tailwind CSS](https://tailwindcss.com)
{f"- [NextAuth.js](https://next-auth.js.org)" if auth == 'nextauth' else ''}
- [TanStack Query](https://tanstack.com/query)

## Deployment

Deploy on Vercel:

```bash
# Install Vercel CLI
npm i -g vercel

# Deploy
vercel
```
"""

    def scaffold_application(
        self,
        framework: str,
        auth: Optional[str] = None,
        state: Optional[str] = None,
        api_url: Optional[str] = None,
        testing: Optional[List[str]] = None
    ) -> Dict[str, str]:
        """Generate complete Next.js application structure."""

        if self.verbose:
            print(f"🏗️  Scaffolding {framework} application...")
            print(f"   Auth: {auth or 'none'}")
            print(f"   State: {state or 'none'}")
            print(f"   API: {api_url or 'not configured'}")

        testing = testing or []
        files = {}

        # Configuration files
        files['package.json'] = json.dumps(
            self.generate_package_json(framework, auth, state, testing),
            indent=2
        )
        files['tsconfig.json'] = json.dumps(self.generate_tsconfig(), indent=2)
        files['tailwind.config.ts'] = self.generate_tailwind_config()
        files['postcss.config.js'] = "module.exports = {\n  plugins: {\n    tailwindcss: {},\n    autoprefixer: {},\n  },\n}\n"
        files['.env.example'] = self.generate_env_example(api_url, auth)
        files['README.md'] = self.generate_readme(framework, auth, state, api_url)

        # Next.js App Router structure
        files['src/app/layout.tsx'] = self.generate_root_layout(auth)
        files['src/app/page.tsx'] = self.generate_home_page()
        files['src/app/globals.css'] = self.generate_global_css()
        files['src/app/dashboard/page.tsx'] = self.generate_dashboard_page(auth)

        # API client
        files['src/lib/api/client.ts'] = self.generate_api_client(api_url)

        # Gitignore
        files['.gitignore'] = """# dependencies
/node_modules
/.pnp
.pnp.js

# testing
/coverage

# next.js
/.next/
/out/

# production
/build

# misc
.DS_Store
*.pem

# debug
npm-debug.log*
yarn-debug.log*
yarn-error.log*

# local env files
.env*.local
.env

# vercel
.vercel

# typescript
*.tsbuildinfo
next-env.d.ts
"""

        return files

    def save_application(self, files: Dict[str, str]) -> Dict[str, str]:
        """Save application files to disk."""
        self.project_path.mkdir(parents=True, exist_ok=True)

        saved_files = {}
        for file_path, content in files.items():
            full_path = self.project_path / file_path

            # Create parent directories
            full_path.parent.mkdir(parents=True, exist_ok=True)

            # In production: Use Claude Code Write tool
            with open(full_path, 'w') as f:
                f.write(content)

            saved_files[file_path] = str(full_path)

            if self.verbose:
                print(f"✅ Created: {full_path}")

        return saved_files

    def update_context(self, app_info: Dict) -> None:
        """Update context file with frontend implementation details."""
        if not self.context_file:
            return

        context = self.context.copy()

        if 'frontend_implementation' not in context:
            context['frontend_implementation'] = {}

        context['frontend_implementation'].update(app_info)

        # In production: Use Claude Code Write tool
        with open(self.context_file, 'w') as f:
            json.dump(context, f, indent=2)

        if self.verbose:
            print(f"📝 Updated context: {self.context_file}")


def main():
    parser = argparse.ArgumentParser(
        description='Generate complete Next.js applications',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  # Generate Next.js app
  python frontend_scaffolder.py ./my-next-app --framework nextjs

  # With authentication
  python frontend_scaffolder.py ./my-app --framework nextjs --auth nextauth

  # With API backend integration
  python frontend_scaffolder.py ./my-app --api-url http://localhost:4000

  # Full stack with all features
  python frontend_scaffolder.py ./my-app --framework nextjs --auth nextauth --state zustand --testing vitest,playwright

  # For orchestrator integration
  python frontend_scaffolder.py ./my-app --context-file .claude/engineering-context.json --json
        """
    )

    parser.add_argument('project_path', help='Path to create project')
    parser.add_argument('--framework', choices=['nextjs'], default='nextjs', help='Frontend framework')
    parser.add_argument('--auth', choices=['nextauth', 'none'], help='Authentication library')
    parser.add_argument('--state', choices=['zustand', 'jotai', 'context', 'none'], help='State management')
    parser.add_argument('--api-url', help='Backend API URL')
    parser.add_argument('--testing', help='Testing frameworks (comma-separated: vitest,playwright)')
    parser.add_argument('--use-latest-patterns', action='store_true', help='Fetch latest patterns from Context7')
    parser.add_argument('--context-file', help='Context file for orchestrator integration')
    parser.add_argument('--json', action='store_true', help='Output JSON for orchestrator')
    parser.add_argument('--verbose', action='store_true', help='Verbose output')

    args = parser.parse_args()

    scaffolder = FrontendScaffolder(
        project_path=args.project_path,
        context_file=args.context_file,
        fetch_latest=args.use_latest_patterns,
        verbose=args.verbose
    )

    # Parse testing frameworks
    testing = args.testing.split(',') if args.testing else []

    # Generate application
    files = scaffolder.scaffold_application(
        framework=args.framework,
        auth=args.auth,
        state=args.state,
        api_url=args.api_url,
        testing=testing
    )

    # Save files
    saved_files = scaffolder.save_application(files)

    # Prepare app info for context
    app_info = {
        'framework': args.framework,
        'version': scaffolder.versions['next'],
        'auth': args.auth,
        'state': args.state,
        'api_url': args.api_url,
        'routes': [
            {'path': '/', 'component': 'src/app/page.tsx'},
            {'path': '/dashboard', 'component': 'src/app/dashboard/page.tsx', 'auth_required': args.auth == 'nextauth'}
        ],
        'api_integration': {
            'client': 'src/lib/api/client.ts',
            'base_url': args.api_url or 'http://localhost:3000'
        }
    }

    # Update context
    if args.context_file:
        scaffolder.update_context(app_info)

    # Output results
    if args.json:
        output = {
            'status': 'success',
            'app_info': app_info,
            'files_created': len(saved_files)
        }
        print(json.dumps(output, indent=2))
    else:
        print("\n" + "="*64)
        print("NEXT.JS APPLICATION GENERATED")
        print("="*64)
        print(f"📁 Project: {args.project_path}")
        print(f"⚡ Framework: {args.framework} {scaffolder.versions['next']}")
        print(f"🔐 Auth: {args.auth or 'none'}")
        print(f"📦 Files created: {len(saved_files)}")
        print("\n📝 Next steps:")
        print(f"   1. cd {args.project_path}")
        print("   2. npm install")
        print("   3. cp .env.example .env")
        print("   4. Update .env with your configuration")
        print("   5. npm run dev")
        print("="*64)


if __name__ == '__main__':
    main()
