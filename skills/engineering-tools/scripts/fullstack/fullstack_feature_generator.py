#!/usr/bin/env python3
"""
Full-Stack Feature Generator

Generates complete end-to-end features with frontend, backend, and database layers.
Creates CRUD operations, real-time features, and type-safe integration.

Usage:
    python fullstack_feature_generator.py <project-path> --feature users --type crud
    python fullstack_feature_generator.py <project-path> --feature chat --type realtime --protocol websocket
    python fullstack_feature_generator.py <project-path> --feature products --api graphql
    python fullstack_feature_generator.py <project-path> --context-file .claude/engineering-context.json --json

For Claude Code integration, this script coordinates with:
- Read tool: Read existing project structure and types
- Write tool: Create feature files across all layers
- Edit tool: Update imports and configuration
- Bash tool: Run database migrations
"""

import argparse
import json
import os
import sys
from pathlib import Path
from typing import Dict, List, Optional, Any


class FullStackFeatureGenerator:
    """Generate complete full-stack features with all layers."""

    FRAMEWORK_VERSIONS = {
        'react': '19.0.0',
        'next': '15.0.0',
        'typescript': '5.3.0',
        'nestjs': '10.3.0',
        'express': '4.18.0',
        'prisma': '5.7.0',
        'zod': '3.22.0',
        'tanstack-query': '5.14.0',
        'socket-io': '4.6.0',
    }

    FEATURE_TYPES = {
        'crud': 'Create, Read, Update, Delete operations',
        'realtime': 'Real-time features with WebSockets or SSE',
        'auth': 'Authentication and authorization',
        'file-upload': 'File upload with storage',
        'search': 'Search with filtering and pagination',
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
            # versions['nestjs'] = context7.get_library_docs('/nestjs/nest')
            if self.verbose:
                print("ℹ️  Context7 integration: Would fetch latest versions here")

        return versions

    def generate_feature(
        self,
        feature_name: str,
        feature_type: str = 'crud',
        api_style: str = 'rest',
        protocol: Optional[str] = None,
        auth_required: bool = False
    ) -> Dict[str, Any]:
        """Generate complete full-stack feature."""

        if self.verbose:
            print(f"🏗️  Generating {feature_type} feature: {feature_name}")
            print(f"   API: {api_style}, Auth: {auth_required}")

        files = {}

        # Generate database schema
        files['database'] = self._generate_prisma_schema(feature_name, feature_type)

        # Generate shared types
        files['shared_types'] = self._generate_shared_types(feature_name, feature_type)

        # Generate backend files
        files['backend'] = self._generate_backend_feature(
            feature_name,
            feature_type,
            api_style,
            protocol,
            auth_required
        )

        # Generate frontend files
        files['frontend'] = self._generate_frontend_feature(
            feature_name,
            feature_type,
            api_style,
            protocol
        )

        # Generate tests
        files['tests'] = self._generate_tests(feature_name, feature_type)

        return files

    def _generate_prisma_schema(self, feature_name: str, feature_type: str) -> str:
        """Generate Prisma schema for feature."""
        entity_name = feature_name.capitalize().rstrip('s')

        schema = f"""
// {entity_name} model for {feature_type} feature

model {entity_name} {{
  id        String   @id @default(uuid())
  createdAt DateTime @default(now())
  updatedAt DateTime @updatedAt
"""

        if feature_type == 'crud':
            schema += f"""  name      String
  description String?
  status    {entity_name}Status @default(ACTIVE)
"""
        elif feature_type == 'realtime':
            schema += f"""  content   String
  userId    String
  roomId    String?
  user      User     @relation(fields: [userId], references: [id])
"""
        elif feature_type == 'auth':
            schema += """  email     String   @unique
  password  String
  role      UserRole @default(USER)
  verified  Boolean  @default(false)
"""

        schema += f"""
  @@map("{feature_name}")
}}
"""

        if feature_type == 'crud':
            schema += f"""
enum {entity_name}Status {{
  ACTIVE
  INACTIVE
  ARCHIVED
}}
"""

        return schema

    def _generate_shared_types(self, feature_name: str, feature_type: str) -> str:
        """Generate shared TypeScript types."""
        entity_name = feature_name.capitalize().rstrip('s')

        return f"""/**
 * Shared types for {feature_name} feature
 *
 * These types are shared between frontend and backend to ensure type safety.
 */

export interface {entity_name} {{
  id: string;
  createdAt: Date;
  updatedAt: Date;
  name: string;
  description?: string;
  status: {entity_name}Status;
}}

export enum {entity_name}Status {{
  ACTIVE = 'ACTIVE',
  INACTIVE = 'INACTIVE',
  ARCHIVED = 'ARCHIVED',
}}

export interface Create{entity_name}Dto {{
  name: string;
  description?: string;
}}

export interface Update{entity_name}Dto {{
  name?: string;
  description?: string;
  status?: {entity_name}Status;
}}

export interface {entity_name}Query {{
  status?: {entity_name}Status;
  search?: string;
  page?: number;
  limit?: number;
}}

export interface {entity_name}Response {{
  data: {entity_name}[];
  total: number;
  page: number;
  limit: number;
}}
"""

    def _generate_backend_feature(
        self,
        feature_name: str,
        feature_type: str,
        api_style: str,
        protocol: Optional[str],
        auth_required: bool
    ) -> Dict[str, str]:
        """Generate backend feature files."""
        entity_name = feature_name.capitalize().rstrip('s')
        files = {}

        # Controller
        files['controller'] = self._generate_controller(
            feature_name,
            entity_name,
            api_style,
            auth_required
        )

        # Service
        files['service'] = self._generate_service(feature_name, entity_name)

        # Repository
        files['repository'] = self._generate_repository(feature_name, entity_name)

        # Validation
        files['validation'] = self._generate_validation(feature_name, entity_name)

        # WebSocket handler (if realtime)
        if feature_type == 'realtime' and protocol == 'websocket':
            files['websocket'] = self._generate_websocket_handler(feature_name, entity_name)

        # Tests
        files['test'] = self._generate_backend_test(feature_name, entity_name)

        return files

    def _generate_controller(
        self,
        feature_name: str,
        entity_name: str,
        api_style: str,
        auth_required: bool
    ) -> str:
        """Generate backend controller."""
        auth_decorator = "@UseGuards(JwtAuthGuard)" if auth_required else ""

        return f"""import {{ Controller, Get, Post, Put, Delete, Body, Param, Query{', UseGuards' if auth_required else ''} }} from '@nestjs/common';
{f"import {{ JwtAuthGuard }} from '../../common/guards/jwt-auth.guard';" if auth_required else ''}
import {{ {entity_name}Service }} from './{feature_name}.service';
import {{ Create{entity_name}Dto, Update{entity_name}Dto, {entity_name}Query }} from '@repo/shared/types/{feature_name}';

@Controller('{feature_name}')
{auth_decorator}
export class {entity_name}Controller {{
  constructor(private readonly {feature_name}Service: {entity_name}Service) {{}}

  @Get()
  async findAll(@Query() query: {entity_name}Query) {{
    return this.{feature_name}Service.findAll(query);
  }}

  @Get(':id')
  async findOne(@Param('id') id: string) {{
    return this.{feature_name}Service.findOne(id);
  }}

  @Post()
  async create(@Body() dto: Create{entity_name}Dto) {{
    return this.{feature_name}Service.create(dto);
  }}

  @Put(':id')
  async update(@Param('id') id: string, @Body() dto: Update{entity_name}Dto) {{
    return this.{feature_name}Service.update(id, dto);
  }}

  @Delete(':id')
  async remove(@Param('id') id: string) {{
    return this.{feature_name}Service.remove(id);
  }}
}}
"""

    def _generate_service(self, feature_name: str, entity_name: str) -> str:
        """Generate backend service."""
        return f"""import {{ Injectable, NotFoundException }} from '@nestjs/common';
import {{ {entity_name}Repository }} from './{feature_name}.repository';
import {{ Create{entity_name}Dto, Update{entity_name}Dto, {entity_name}Query }} from '@repo/shared/types/{feature_name}';

@Injectable()
export class {entity_name}Service {{
  constructor(private readonly repository: {entity_name}Repository) {{}}

  async findAll(query: {entity_name}Query) {{
    return this.repository.findAll(query);
  }}

  async findOne(id: string) {{
    const entity = await this.repository.findById(id);
    if (!entity) {{
      throw new NotFoundException(`{entity_name} with ID ${{id}} not found`);
    }}
    return entity;
  }}

  async create(dto: Create{entity_name}Dto) {{
    return this.repository.create(dto);
  }}

  async update(id: string, dto: Update{entity_name}Dto) {{
    const exists = await this.repository.findById(id);
    if (!exists) {{
      throw new NotFoundException(`{entity_name} with ID ${{id}} not found`);
    }}
    return this.repository.update(id, dto);
  }}

  async remove(id: string) {{
    const exists = await this.repository.findById(id);
    if (!exists) {{
      throw new NotFoundException(`{entity_name} with ID ${{id}} not found`);
    }}
    return this.repository.delete(id);
  }}
}}
"""

    def _generate_repository(self, feature_name: str, entity_name: str) -> str:
        """Generate repository for data access."""
        return f"""import {{ Injectable }} from '@nestjs/common';
import {{ PrismaService }} from '../../common/services/prisma.service';
import {{ Create{entity_name}Dto, Update{entity_name}Dto, {entity_name}Query }} from '@repo/shared/types/{feature_name}';

@Injectable()
export class {entity_name}Repository {{
  constructor(private readonly prisma: PrismaService) {{}}

  async findAll(query: {entity_name}Query) {{
    const {{ status, search, page = 1, limit = 10 }} = query;

    const where: any = {{}};
    if (status) where.status = status;
    if (search) {{
      where.OR = [
        {{ name: {{ contains: search, mode: 'insensitive' }} }},
        {{ description: {{ contains: search, mode: 'insensitive' }} }},
      ];
    }}

    const [data, total] = await Promise.all([
      this.prisma.{feature_name.rstrip('s')}.findMany({{
        where,
        skip: (page - 1) * limit,
        take: limit,
        orderBy: {{ createdAt: 'desc' }},
      }}),
      this.prisma.{feature_name.rstrip('s')}.count({{ where }}),
    ]);

    return {{ data, total, page, limit }};
  }}

  async findById(id: string) {{
    return this.prisma.{feature_name.rstrip('s')}.findUnique({{ where: {{ id }} }});
  }}

  async create(dto: Create{entity_name}Dto) {{
    return this.prisma.{feature_name.rstrip('s')}.create({{ data: dto }});
  }}

  async update(id: string, dto: Update{entity_name}Dto) {{
    return this.prisma.{feature_name.rstrip('s')}.update({{
      where: {{ id }},
      data: dto,
    }});
  }}

  async delete(id: string) {{
    return this.prisma.{feature_name.rstrip('s')}.delete({{ where: {{ id }} }});
  }}
}}
"""

    def _generate_validation(self, feature_name: str, entity_name: str) -> str:
        """Generate Zod validation schemas."""
        return f"""import {{ z }} from 'zod';
import {{ {entity_name}Status }} from '@repo/shared/types/{feature_name}';

export const create{entity_name}Schema = z.object({{
  name: z.string().min(1).max(255),
  description: z.string().optional(),
}});

export const update{entity_name}Schema = z.object({{
  name: z.string().min(1).max(255).optional(),
  description: z.string().optional(),
  status: z.nativeEnum({entity_name}Status).optional(),
}});

export const {feature_name}QuerySchema = z.object({{
  status: z.nativeEnum({entity_name}Status).optional(),
  search: z.string().optional(),
  page: z.coerce.number().int().min(1).default(1),
  limit: z.coerce.number().int().min(1).max(100).default(10),
}});
"""

    def _generate_websocket_handler(self, feature_name: str, entity_name: str) -> str:
        """Generate WebSocket event handler."""
        return f"""import {{
  WebSocketGateway,
  SubscribeMessage,
  MessageBody,
  ConnectedSocket,
  OnGatewayConnection,
  OnGatewayDisconnect,
}} from '@nestjs/websockets';
import {{ Socket }} from 'socket.io';
import {{ {entity_name}Service }} from './{feature_name}.service';

@WebSocketGateway({{ namespace: '/{feature_name}' }})
export class {entity_name}Gateway implements OnGatewayConnection, OnGatewayDisconnect {{
  constructor(private readonly {feature_name}Service: {entity_name}Service) {{}}

  handleConnection(client: Socket) {{
    console.log(`Client connected: ${{client.id}}`);
  }}

  handleDisconnect(client: Socket) {{
    console.log(`Client disconnected: ${{client.id}}`);
  }}

  @SubscribeMessage('create')
  async handleCreate(@MessageBody() data: any, @ConnectedSocket() client: Socket) {{
    const result = await this.{feature_name}Service.create(data);
    client.broadcast.emit('{feature_name}:created', result);
    return result;
  }}

  @SubscribeMessage('update')
  async handleUpdate(@MessageBody() data: any, @ConnectedSocket() client: Socket) {{
    const result = await this.{feature_name}Service.update(data.id, data);
    client.broadcast.emit('{feature_name}:updated', result);
    return result;
  }}
}}
"""

    def _generate_backend_test(self, feature_name: str, entity_name: str) -> str:
        """Generate backend tests."""
        return f"""import {{ Test, TestingModule }} from '@nestjs/testing';
import {{ {entity_name}Controller }} from './{feature_name}.controller';
import {{ {entity_name}Service }} from './{feature_name}.service';

describe('{entity_name}Controller', () => {{
  let controller: {entity_name}Controller;
  let service: {entity_name}Service;

  beforeEach(async () => {{
    const module: TestingModule = await Test.createTestingModule({{
      controllers: [{entity_name}Controller],
      providers: [
        {{
          provide: {entity_name}Service,
          useValue: {{
            findAll: jest.fn(),
            findOne: jest.fn(),
            create: jest.fn(),
            update: jest.fn(),
            remove: jest.fn(),
          }},
        }},
      ],
    }}).compile();

    controller = module.get<{entity_name}Controller>({entity_name}Controller);
    service = module.get<{entity_name}Service>({entity_name}Service);
  }});

  it('should be defined', () => {{
    expect(controller).toBeDefined();
  }});

  describe('findAll', () => {{
    it('should return array of {feature_name}', async () => {{
      const result = {{ data: [], total: 0, page: 1, limit: 10 }};
      jest.spyOn(service, 'findAll').mockResolvedValue(result);

      expect(await controller.findAll({{}})).toBe(result);
    }});
  }});

  describe('create', () => {{
    it('should create a new {feature_name.rstrip('s')}', async () => {{
      const dto = {{ name: 'Test' }};
      const result = {{ id: '1', ...dto, createdAt: new Date(), updatedAt: new Date() }};
      jest.spyOn(service, 'create').mockResolvedValue(result);

      expect(await controller.create(dto)).toBe(result);
    }});
  }});
}});
"""

    def _generate_frontend_feature(
        self,
        feature_name: str,
        feature_type: str,
        api_style: str,
        protocol: Optional[str]
    ) -> Dict[str, str]:
        """Generate frontend feature files."""
        entity_name = feature_name.capitalize().rstrip('s')
        files = {}

        # API hooks
        files['hooks'] = self._generate_api_hooks(feature_name, entity_name)

        # Components
        files['list_component'] = self._generate_list_component(feature_name, entity_name)
        files['form_component'] = self._generate_form_component(feature_name, entity_name)
        files['card_component'] = self._generate_card_component(feature_name, entity_name)

        # Types
        files['types'] = f"export * from '@repo/shared/types/{feature_name}';"

        # Tests
        files['test'] = self._generate_frontend_test(feature_name, entity_name)

        return files

    def _generate_api_hooks(self, feature_name: str, entity_name: str) -> str:
        """Generate TanStack Query hooks for API integration."""
        return f"""'use client';

import {{ useQuery, useMutation, useQueryClient }} from '@tanstack/react-query';
import type {{
  {entity_name},
  Create{entity_name}Dto,
  Update{entity_name}Dto,
  {entity_name}Query,
  {entity_name}Response,
}} from '@repo/shared/types/{feature_name}';

const API_URL = process.env.NEXT_PUBLIC_API_URL || 'http://localhost:4000';

// Fetch all {feature_name}
export function use{entity_name}s(query: {entity_name}Query = {{}}) {{
  return useQuery({{
    queryKey: ['{feature_name}', query],
    queryFn: async (): Promise<{entity_name}Response> => {{
      const params = new URLSearchParams(query as any);
      const response = await fetch(`${{API_URL}}/{feature_name}?${{params}}`);
      if (!response.ok) throw new Error('Failed to fetch {feature_name}');
      return response.json();
    }},
  }});
}}

// Fetch single {feature_name.rstrip('s')}
export function use{entity_name}(id: string) {{
  return useQuery({{
    queryKey: ['{feature_name}', id],
    queryFn: async (): Promise<{entity_name}> => {{
      const response = await fetch(`${{API_URL}}/{feature_name}/${{id}}`);
      if (!response.ok) throw new Error('Failed to fetch {feature_name.rstrip('s')}');
      return response.json();
    }},
    enabled: !!id,
  }});
}}

// Create {feature_name.rstrip('s')}
export function useCreate{entity_name}() {{
  const queryClient = useQueryClient();

  return useMutation({{
    mutationFn: async (dto: Create{entity_name}Dto): Promise<{entity_name}> => {{
      const response = await fetch(`${{API_URL}}/{feature_name}`, {{
        method: 'POST',
        headers: {{ 'Content-Type': 'application/json' }},
        body: JSON.stringify(dto),
      }});
      if (!response.ok) throw new Error('Failed to create {feature_name.rstrip('s')}');
      return response.json();
    }},
    onSuccess: () => {{
      queryClient.invalidateQueries({{ queryKey: ['{feature_name}'] }});
    }},
  }});
}}

// Update {feature_name.rstrip('s')}
export function useUpdate{entity_name}() {{
  const queryClient = useQueryClient();

  return useMutation({{
    mutationFn: async ({{ id, dto }}: {{ id: string; dto: Update{entity_name}Dto }}): Promise<{entity_name}> => {{
      const response = await fetch(`${{API_URL}}/{feature_name}/${{id}}`, {{
        method: 'PUT',
        headers: {{ 'Content-Type': 'application/json' }},
        body: JSON.stringify(dto),
      }});
      if (!response.ok) throw new Error('Failed to update {feature_name.rstrip('s')}');
      return response.json();
    }},
    onSuccess: () => {{
      queryClient.invalidateQueries({{ queryKey: ['{feature_name}'] }});
    }},
  }});
}}

// Delete {feature_name.rstrip('s')}
export function useDelete{entity_name}() {{
  const queryClient = useQueryClient();

  return useMutation({{
    mutationFn: async (id: string): Promise<void> => {{
      const response = await fetch(`${{API_URL}}/{feature_name}/${{id}}`, {{
        method: 'DELETE',
      }});
      if (!response.ok) throw new Error('Failed to delete {feature_name.rstrip('s')}');
    }},
    onSuccess: () => {{
      queryClient.invalidateQueries({{ queryKey: ['{feature_name}'] }});
    }},
  }});
}}
"""

    def _generate_list_component(self, feature_name: str, entity_name: str) -> str:
        """Generate list component."""
        return f"""'use client';

import {{ use{entity_name}s }} from '../hooks/use{entity_name}s';
import {{ {entity_name}Card }} from './{entity_name}Card';

export function {entity_name}List() {{
  const {{ data, isLoading, error }} = use{entity_name}s();

  if (isLoading) {{
    return <div className="text-center">Loading {feature_name}...</div>;
  }}

  if (error) {{
    return <div className="text-red-500">Error loading {feature_name}</div>;
  }}

  return (
    <div className="space-y-4">
      <h2 className="text-2xl font-bold">{entity_name}s</h2>
      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
        {{data?.data.map((item) => (
          <{entity_name}Card key={{item.id}} {feature_name.rstrip('s')}={{item}} />
        ))}}
      </div>
    </div>
  );
}}
"""

    def _generate_form_component(self, feature_name: str, entity_name: str) -> str:
        """Generate form component."""
        return f"""'use client';

import {{ useState }} from 'react';
import {{ useCreate{entity_name} }} from '../hooks/use{entity_name}s';
import type {{ Create{entity_name}Dto }} from '@repo/shared/types/{feature_name}';

export function {entity_name}Form() {{
  const [formData, setFormData] = useState<Create{entity_name}Dto>({{ name: '', description: '' }});
  const createMutation = useCreate{entity_name}();

  const handleSubmit = (e: React.FormEvent) => {{
    e.preventDefault();
    createMutation.mutate(formData);
    setFormData({{ name: '', description: '' }});
  }};

  return (
    <form onSubmit={{handleSubmit}} className="space-y-4">
      <div>
        <label htmlFor="name" className="block text-sm font-medium">
          Name
        </label>
        <input
          id="name"
          type="text"
          value={{formData.name}}
          onChange={{(e) => setFormData({{ ...formData, name: e.target.value }})}}
          className="mt-1 block w-full rounded-md border-gray-300 shadow-sm"
          required
        />
      </div>

      <div>
        <label htmlFor="description" className="block text-sm font-medium">
          Description
        </label>
        <textarea
          id="description"
          value={{formData.description || ''}}
          onChange={{(e) => setFormData({{ ...formData, description: e.target.value }})}}
          className="mt-1 block w-full rounded-md border-gray-300 shadow-sm"
          rows={{3}}
        />
      </div>

      <button
        type="submit"
        disabled={{createMutation.isPending}}
        className="px-4 py-2 bg-blue-500 text-white rounded hover:bg-blue-600 disabled:opacity-50"
      >
        {{createMutation.isPending ? 'Creating...' : 'Create {entity_name}'}}
      </button>
    </form>
  );
}}
"""

    def _generate_card_component(self, feature_name: str, entity_name: str) -> str:
        """Generate card component."""
        return f"""'use client';

import type {{ {entity_name} }} from '@repo/shared/types/{feature_name}';

interface {entity_name}CardProps {{
  {feature_name.rstrip('s')}: {entity_name};
}}

export function {entity_name}Card({{ {feature_name.rstrip('s')} }}: {entity_name}CardProps) {{
  return (
    <div className="p-4 border rounded-lg shadow-sm hover:shadow-md transition-shadow">
      <h3 className="text-lg font-semibold">{{{feature_name.rstrip('s')}.name}}</h3>
      {{({feature_name.rstrip('s')}.description && (
        <p className="text-gray-600 mt-2">{{{feature_name.rstrip('s')}.description}}</p>
      ))}}
      <div className="mt-4 flex items-center justify-between">
        <span className="text-sm text-gray-500">
          Status: {{{feature_name.rstrip('s')}.status}}
        </span>
      </div>
    </div>
  );
}}
"""

    def _generate_frontend_test(self, feature_name: str, entity_name: str) -> str:
        """Generate frontend tests."""
        return f"""import {{ render, screen, waitFor }} from '@testing-library/react';
import {{ QueryClient, QueryClientProvider }} from '@tanstack/react-query';
import {{ {entity_name}List }} from '../components/{entity_name}List';

const queryClient = new QueryClient({{
  defaultOptions: {{
    queries: {{ retry: false }},
  }},
}});

const wrapper = ({{ children }}: {{ children: React.ReactNode }}) => (
  <QueryClientProvider client={{queryClient}}>{{children}}</QueryClientProvider>
);

describe('{entity_name}List', () => {{
  it('renders loading state', () => {{
    render(<{entity_name}List />, {{ wrapper }});
    expect(screen.getByText(/loading/i)).toBeInTheDocument();
  }});

  it('renders {feature_name} when loaded', async () => {{
    render(<{entity_name}List />, {{ wrapper }});
    await waitFor(() => {{
      expect(screen.getByText(/{entity_name}s/i)).toBeInTheDocument();
    }});
  }});
}});
"""

    def _generate_tests(self, feature_name: str, feature_type: str) -> Dict[str, str]:
        """Generate integration and E2E tests."""
        return {{
            'integration': f"""// Integration test for {feature_name} feature
describe('{feature_name} integration', () => {{
  it('should create, read, update, and delete {feature_name}', async () => {{
    // Test implementation
  }});
}});
""",
            'e2e': f"""// E2E test for {feature_name} feature
describe('{feature_name} E2E', () => {{
  it('should complete user workflow', async () => {{
    // Test implementation
  }});
}});
"""
        }}

    def save_feature(
        self,
        feature_name: str,
        files: Dict[str, Any]
    ) -> Dict[str, List[str]]:
        """Save feature files to appropriate directories."""

        saved_files = {{
            'database': [],
            'backend': [],
            'frontend': [],
            'shared': [],
            'tests': []
        }}

        # Save database schema
        if 'database' in files:
            schema_path = self.project_path / 'apps' / 'backend' / 'prisma' / f'{feature_name}.prisma'
            schema_path.parent.mkdir(parents=True, exist_ok=True)
            with open(schema_path, 'w') as f:
                f.write(files['database'])
            saved_files['database'].append(str(schema_path))

        # Save shared types
        if 'shared_types' in files:
            types_path = self.project_path / 'packages' / 'shared' / 'types' / f'{feature_name}.ts'
            types_path.parent.mkdir(parents=True, exist_ok=True)
            with open(types_path, 'w') as f:
                f.write(files['shared_types'])
            saved_files['shared'].append(str(types_path))

        # Save backend files
        if 'backend' in files:
            backend_dir = self.project_path / 'apps' / 'backend' / 'src' / 'features' / feature_name
            backend_dir.mkdir(parents=True, exist_ok=True)

            for filename, content in files['backend'].items():
                file_path = backend_dir / f'{feature_name}.{filename}.ts'
                with open(file_path, 'w') as f:
                    f.write(content)
                saved_files['backend'].append(str(file_path))

        # Save frontend files
        if 'frontend' in files:
            frontend_dir = self.project_path / 'apps' / 'frontend' / 'src' / 'features' / feature_name
            (frontend_dir / 'components').mkdir(parents=True, exist_ok=True)
            (frontend_dir / 'hooks').mkdir(parents=True, exist_ok=True)

            for filename, content in files['frontend'].items():
                if 'component' in filename:
                    file_path = frontend_dir / 'components' / f'{filename}.tsx'
                elif 'hooks' in filename:
                    file_path = frontend_dir / 'hooks' / f'use{feature_name.capitalize()}.ts'
                else:
                    file_path = frontend_dir / f'{filename}.ts'

                file_path.parent.mkdir(parents=True, exist_ok=True)
                with open(file_path, 'w') as f:
                    f.write(content)
                saved_files['frontend'].append(str(file_path))

        if self.verbose:
            print(f"✅ Feature '{feature_name}' generated successfully")
            print(f"   Files created: {sum(len(v) for v in saved_files.values())}")

        return saved_files

    def update_context(self, feature_info: Dict) -> None:
        """Update context file with feature information."""
        if not self.context_file:
            return

        context = self.context.copy()

        if 'fullstack_implementation' not in context:
            context['fullstack_implementation'] = {{'features': []}}

        context['fullstack_implementation']['features'].append(feature_info)

        with open(self.context_file, 'w') as f:
            json.dump(context, f, indent=2)

        if self.verbose:
            print(f"📝 Updated context: {self.context_file}")


def main():
    parser = argparse.ArgumentParser(
        description='Generate complete full-stack features',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  # Generate CRUD feature
  python fullstack_feature_generator.py ./my-app --feature users --type crud

  # Generate real-time feature
  python fullstack_feature_generator.py ./my-app --feature chat --type realtime --protocol websocket

  # With authentication
  python fullstack_feature_generator.py ./my-app --feature dashboard --auth jwt

  # For orchestrator integration
  python fullstack_feature_generator.py ./my-app --context-file .claude/engineering-context.json --json
        """
    )

    parser.add_argument('project_path', help='Path to project directory')
    parser.add_argument('--feature', required=True, help='Feature name (e.g., users, products)')
    parser.add_argument(
        '--type',
        choices=list(FullStackFeatureGenerator.FEATURE_TYPES.keys()),
        default='crud',
        help='Feature type'
    )
    parser.add_argument('--api', choices=['rest', 'graphql'], default='rest', help='API style')
    parser.add_argument('--protocol', choices=['websocket', 'sse'], help='Real-time protocol')
    parser.add_argument('--auth', action='store_true', help='Require authentication')
    parser.add_argument('--context-file', help='Context file for orchestrator integration')
    parser.add_argument('--json', action='store_true', help='Output JSON for orchestrator')
    parser.add_argument('--verbose', action='store_true', help='Verbose output')

    args = parser.parse_args()

    generator = FullStackFeatureGenerator(
        project_path=args.project_path,
        context_file=args.context_file,
        verbose=args.verbose
    )

    # Generate feature
    files = generator.generate_feature(
        feature_name=args.feature,
        feature_type=args.type,
        api_style=args.api,
        protocol=args.protocol,
        auth_required=args.auth
    )

    # Save feature
    saved_files = generator.save_feature(args.feature, files)

    # Prepare feature info
    feature_info = {{
        'name': args.feature,
        'type': args.type,
        'backend': saved_files['backend'],
        'frontend': saved_files['frontend'],
        'shared': saved_files['shared'],
        'database': saved_files['database'],
        'tests': saved_files['tests']
    }}

    # Update context
    if args.context_file:
        generator.update_context(feature_info)

    # Output results
    if args.json:
        output = {{
            'status': 'success',
            'feature': feature_info,
            'files_created': sum(len(v) for v in saved_files.values())
        }}
        print(json.dumps(output, indent=2))
    else:
        print("\n" + "="*64)
        print("FULL-STACK FEATURE GENERATED")
        print("="*64)
        print(f"📦 Feature: {args.feature}")
        print(f"🎯 Type: {args.type}")
        print(f"📂 Files created: {sum(len(v) for v in saved_files.values())}")
        print("\n📝 Next steps:")
        print("   1. Run database migration: pnpm db:migrate")
        print("   2. Start development servers: pnpm dev")
        print("   3. Test the feature: pnpm test")
        print("="*64)


if __name__ == '__main__':
    main()
