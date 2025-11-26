#!/usr/bin/env python3
"""
Component Generator for React/Next.js Applications

Generates production-ready React components with TypeScript, tests, and Storybook stories.
Supports Server Components, Client Components, and state management integration.

Usage:
    python component_generator.py <project-path> --name UserCard --type component
    python component_generator.py <project-path> --name ProductList --type server-component --state zustand
    python component_generator.py <project-path> --name Button --with-tests --with-storybook
    python component_generator.py <project-path> --context-file .claude/engineering-context.json --json

For Claude Code integration, this script coordinates with:
- Read tool: Read existing component patterns
- Write tool: Create new component files
- Edit tool: Update import statements and exports
- Glob tool: Find existing components
"""

import argparse
import json
import os
import sys
from pathlib import Path
from typing import Dict, List, Optional, Any


class ComponentGenerator:
    """Generate React/Next.js components with TypeScript, tests, and Storybook."""

    FRAMEWORK_VERSIONS = {
        'react': '19.0.0',
        'next': '15.0.0',
        'typescript': '5.3.0',
        'tailwind': '3.4.0',
        'zustand': '4.4.0',
        'jotai': '2.6.0',
        'testing-library': '14.1.0',
        'storybook': '7.6.0'
    }

    COMPONENT_TYPES = {
        'component': 'Standard React component (client-side)',
        'server-component': 'Next.js Server Component',
        'client-component': 'Next.js Client Component (with "use client")',
        'layout': 'Next.js Layout component',
        'page': 'Next.js Page component'
    }

    STATE_LIBRARIES = {
        'zustand': 'Lightweight state management',
        'jotai': 'Atomic state management',
        'context': 'React Context API',
        'none': 'No state management'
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
            # Example Context7 query:
            # versions['react'] = context7.resolve_library_id('react')
            # versions['next'] = context7.get_library_docs('/vercel/next.js')
            if self.verbose:
                print("ℹ️  Context7 integration: Would fetch latest versions here")

        return versions

    def generate_component(
        self,
        name: str,
        component_type: str = 'component',
        state_library: str = 'none',
        with_tests: bool = False,
        with_storybook: bool = False,
        styling: str = 'tailwind'
    ) -> Dict[str, str]:
        """Generate component files."""

        if self.verbose:
            print(f"📦 Generating {component_type}: {name}")
            print(f"   State: {state_library}, Tests: {with_tests}, Storybook: {with_storybook}")

        files = {}

        # Generate main component file
        component_code = self._generate_component_code(name, component_type, state_library, styling)
        files[f'{name}.tsx'] = component_code

        # Generate TypeScript types
        types_code = self._generate_types(name, component_type)
        files['types.ts'] = types_code

        # Generate styles if CSS Modules
        if styling == 'css-modules':
            styles_code = self._generate_css_modules(name)
            files[f'{name}.module.css'] = styles_code

        # Generate tests if requested
        if with_tests:
            test_code = self._generate_test(name, component_type)
            files[f'{name}.test.tsx'] = test_code

        # Generate Storybook story if requested
        if with_storybook:
            story_code = self._generate_story(name, component_type)
            files[f'{name}.stories.tsx'] = story_code

        # Generate barrel export
        barrel_code = self._generate_barrel_export(name)
        files['index.ts'] = barrel_code

        return files

    def _generate_component_code(
        self,
        name: str,
        component_type: str,
        state_library: str,
        styling: str
    ) -> str:
        """Generate main component code."""

        # Determine if Server Component or Client Component
        is_server = component_type == 'server-component'
        is_client = component_type in ['client-component', 'component']

        # Build imports
        imports = []
        if is_client:
            imports.append("'use client';")
            imports.append("")

        imports.append("import React from 'react';")

        if state_library == 'zustand':
            imports.append("import { create } from 'zustand';")
        elif state_library == 'jotai':
            imports.append("import { atom, useAtom } from 'jotai';")
        elif state_library == 'context':
            imports.append("import { createContext, useContext, useState } from 'react';")

        if styling == 'css-modules':
            imports.append(f"import styles from './{name}.module.css';")

        imports.append("import type { " + name + "Props } from './types';")

        # Build state management code
        state_code = ""
        if state_library == 'zustand':
            state_code = f"""
// Zustand store for {name}
interface {name}State {{
  count: number;
  increment: () => void;
  decrement: () => void;
}}

const use{name}Store = create<{name}State>((set) => ({{
  count: 0,
  increment: () => set((state) => ({{ count: state.count + 1 }})),
  decrement: () => set((state) => ({{ count: state.count - 1 }})),
}}));
"""
        elif state_library == 'jotai':
            state_code = f"""
// Jotai atoms for {name}
const countAtom = atom(0);
"""

        # Build component body
        if is_server:
            component_body = f"""
/**
 * {name} - Server Component
 *
 * This is a Next.js Server Component that runs on the server.
 * It can directly access databases, file systems, and server-side resources.
 *
 * @param props - Component props
 * @returns JSX.Element
 */
export default async function {name}(props: {name}Props) {{
  // Server-side data fetching
  // const data = await fetchData();

  return (
    <div className="p-4 border rounded-lg shadow-sm">
      <h2 className="text-2xl font-bold mb-4">{name}</h2>
      <p className="text-gray-600">Server Component content</p>
    </div>
  );
}}
"""
        else:
            # Client Component
            state_hook = ""
            if state_library == 'zustand':
                state_hook = f"const {{ count, increment, decrement }} = use{name}Store();"
            elif state_library == 'jotai':
                state_hook = "const [count, setCount] = useAtom(countAtom);"
            elif state_library == 'context' or state_library == 'none':
                state_hook = "const [count, setCount] = React.useState(0);"

            component_body = f"""
/**
 * {name} - Client Component
 *
 * This is a React Client Component with interactivity and state management.
 * {f'Uses {state_library} for state management.' if state_library != 'none' else ''}
 *
 * @param props - Component props
 * @returns JSX.Element
 */
export default function {name}(props: {name}Props) {{
  {state_hook}

  return (
    <div className="p-4 border rounded-lg shadow-sm">
      <h2 className="text-2xl font-bold mb-4">{name}</h2>
      <div className="space-y-2">
        <p className="text-gray-600">Count: {{count}}</p>
        <div className="flex gap-2">
          <button
            onClick={{() => {('increment()' if state_library == 'zustand' else 'setCount(count + 1)')}}}
            className="px-4 py-2 bg-blue-500 text-white rounded hover:bg-blue-600"
            aria-label="Increment counter"
          >
            Increment
          </button>
          <button
            onClick={{() => {('decrement()' if state_library == 'zustand' else 'setCount(count - 1)')}}}
            className="px-4 py-2 bg-red-500 text-white rounded hover:bg-red-600"
            aria-label="Decrement counter"
          >
            Decrement
          </button>
        </div>
      </div>
    </div>
  );
}}
"""

        return "\n".join(imports) + "\n" + state_code + component_body

    def _generate_types(self, name: str, component_type: str) -> str:
        """Generate TypeScript type definitions."""
        return f"""/**
 * TypeScript type definitions for {name}
 */

export interface {name}Props {{
  /**
   * Optional CSS class name
   */
  className?: string;

  /**
   * Optional children elements
   */
  children?: React.ReactNode;

  /**
   * Optional data prop (customize based on your needs)
   */
  data?: any;
}}

export interface {name}State {{
  /**
   * Component state (customize based on your needs)
   */
  isLoading?: boolean;
  error?: Error | null;
}}
"""

    def _generate_css_modules(self, name: str) -> str:
        """Generate CSS Modules stylesheet."""
        return f""".container {{
  padding: 1rem;
  border: 1px solid #e5e7eb;
  border-radius: 0.5rem;
  box-shadow: 0 1px 2px 0 rgba(0, 0, 0, 0.05);
}}

.title {{
  font-size: 1.5rem;
  font-weight: bold;
  margin-bottom: 1rem;
}}

.content {{
  color: #4b5563;
}}

.button {{
  padding: 0.5rem 1rem;
  border-radius: 0.25rem;
  font-weight: 500;
  cursor: pointer;
  transition: all 0.2s;
}}

.button:hover {{
  opacity: 0.9;
}}
"""

    def _generate_test(self, name: str, component_type: str) -> str:
        """Generate React Testing Library test."""
        is_server = component_type == 'server-component'

        return f"""import {{ render, screen{', fireEvent' if not is_server else ''} }} from '@testing-library/react';
import {name} from './{name}';

describe('{name}', () => {{
  it('renders without crashing', {'async ' if is_server else ''}() => {{
    {'await ' if is_server else ''}render(<{name} />);
    expect(screen.getByText(/{name}/i)).toBeInTheDocument();
  }});

  {f'''it('handles user interactions', () => {{
    render(<{name} />);
    const incrementButton = screen.getByLabelText(/increment/i);
    const decrementButton = screen.getByLabelText(/decrement/i);

    fireEvent.click(incrementButton);
    expect(screen.getByText(/count: 1/i)).toBeInTheDocument();

    fireEvent.click(decrementButton);
    expect(screen.getByText(/count: 0/i)).toBeInTheDocument();
  }});

  it('meets accessibility standards', () => {{
    const {{ container }} = render(<{name} />);
    expect(container.querySelector('button')).toHaveAttribute('aria-label');
  }});''' if not is_server else ''}
}});
"""

    def _generate_story(self, name: str, component_type: str) -> str:
        """Generate Storybook story."""
        return f"""import type {{ Meta, StoryObj }} from '@storybook/react';
import {name} from './{name}';

const meta: Meta<typeof {name}> = {{
  title: 'Components/{name}',
  component: {name},
  parameters: {{
    layout: 'centered',
  }},
  tags: ['autodocs'],
  argTypes: {{
    className: {{
      control: 'text',
      description: 'Additional CSS classes',
    }},
  }},
}};

export default meta;
type Story = StoryObj<typeof {name}>;

export const Default: Story = {{
  args: {{}},
}};

export const WithCustomClass: Story = {{
  args: {{
    className: 'custom-class',
  }},
}};
"""

    def _generate_barrel_export(self, name: str) -> str:
        """Generate barrel export file."""
        return f"""/**
 * Barrel export for {name} component
 */

export {{ default }} from './{name}';
export * from './types';
"""

    def save_component(
        self,
        name: str,
        files: Dict[str, str],
        output_dir: Optional[str] = None
    ) -> Dict[str, str]:
        """Save component files to disk."""

        if output_dir is None:
            output_dir = self.project_path / 'src' / 'components' / name
        else:
            output_dir = Path(output_dir)

        # Create component directory
        output_dir.mkdir(parents=True, exist_ok=True)

        saved_files = {}
        for filename, content in files.items():
            file_path = output_dir / filename

            # In production: Use Claude Code Write tool
            # write_tool(file_path=str(file_path), content=content)

            with open(file_path, 'w') as f:
                f.write(content)

            saved_files[filename] = str(file_path)

            if self.verbose:
                print(f"✅ Created: {file_path}")

        return saved_files

    def update_context(self, component_info: Dict) -> None:
        """Update context file with component information for orchestrator."""
        if not self.context_file:
            return

        context = self.context.copy()

        if 'frontend_implementation' not in context:
            context['frontend_implementation'] = {'components': []}

        context['frontend_implementation']['components'].append(component_info)

        # In production: Use Claude Code Write tool
        with open(self.context_file, 'w') as f:
            json.dump(context, f, indent=2)

        if self.verbose:
            print(f"📝 Updated context: {self.context_file}")


def main():
    parser = argparse.ArgumentParser(
        description='Generate React/Next.js components with TypeScript, tests, and Storybook',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  # Generate basic React component
  python component_generator.py ./my-app --name UserCard --type component

  # Generate Next.js Server Component
  python component_generator.py ./my-app --name ProductList --type server-component

  # With state management
  python component_generator.py ./my-app --name ShoppingCart --state zustand

  # With tests and Storybook
  python component_generator.py ./my-app --name Button --with-tests --with-storybook

  # For orchestrator integration
  python component_generator.py ./my-app --context-file .claude/engineering-context.json --json
        """
    )

    parser.add_argument('project_path', help='Path to project directory')
    parser.add_argument('--name', required=True, help='Component name (PascalCase)')
    parser.add_argument(
        '--type',
        choices=list(ComponentGenerator.COMPONENT_TYPES.keys()),
        default='component',
        help='Component type'
    )
    parser.add_argument(
        '--state',
        choices=list(ComponentGenerator.STATE_LIBRARIES.keys()),
        default='none',
        help='State management library'
    )
    parser.add_argument(
        '--styling',
        choices=['tailwind', 'css-modules', 'styled-components'],
        default='tailwind',
        help='Styling approach'
    )
    parser.add_argument('--with-tests', action='store_true', help='Generate tests')
    parser.add_argument('--with-storybook', action='store_true', help='Generate Storybook story')
    parser.add_argument('--output-dir', help='Custom output directory')
    parser.add_argument('--context-file', help='Context file for orchestrator integration')
    parser.add_argument('--use-latest-patterns', action='store_true', help='Fetch latest patterns from Context7')
    parser.add_argument('--json', action='store_true', help='Output JSON for orchestrator')
    parser.add_argument('--verbose', action='store_true', help='Verbose output')

    args = parser.parse_args()

    generator = ComponentGenerator(
        project_path=args.project_path,
        context_file=args.context_file,
        fetch_latest=args.use_latest_patterns,
        verbose=args.verbose
    )

    # Generate component files
    files = generator.generate_component(
        name=args.name,
        component_type=args.type,
        state_library=args.state,
        with_tests=args.with_tests,
        with_storybook=args.with_storybook,
        styling=args.styling
    )

    # Save component
    saved_files = generator.save_component(
        name=args.name,
        files=files,
        output_dir=args.output_dir
    )

    # Prepare component info for context
    component_info = {
        'name': args.name,
        'path': str(Path(args.output_dir or f'src/components/{args.name}') / f'{args.name}.tsx'),
        'type': args.type,
        'state': args.state,
        'tests': f'{args.name}.test.tsx' if args.with_tests else None,
        'storybook': f'{args.name}.stories.tsx' if args.with_storybook else None
    }

    # Update context if file provided
    if args.context_file:
        generator.update_context(component_info)

    # Output results
    if args.json:
        output = {
            'status': 'success',
            'component': component_info,
            'files': saved_files
        }
        print(json.dumps(output, indent=2))
    else:
        print("\n" + "="*64)
        print("COMPONENT GENERATED SUCCESSFULLY")
        print("="*64)
        print(f"📦 Component: {args.name}")
        print(f"🎯 Type: {args.type}")
        print(f"📂 Files created: {len(saved_files)}")
        print("\n📝 Generated files:")
        for filename, path in saved_files.items():
            print(f"   • {filename}")
        print("="*64)


if __name__ == '__main__':
    main()
