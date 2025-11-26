#!/usr/bin/env python3
"""
Database Migration Tool - Schema Design & Optimization
Generate Prisma schemas, create migrations, and optimize queries.
"""

import argparse
import json
import logging
from pathlib import Path
from typing import Dict, List, Any, Optional
from datetime import datetime
from enum import Enum

class DatabaseType(Enum):
    POSTGRES = "postgresql"
    MYSQL = "mysql"
    MONGODB = "mongodb"
    SQLITE = "sqlite"

class MigrationTool:
    """Database schema design and migration tool."""

    def __init__(self, project_path: str):
        self.project_path = Path(project_path)
        self.prisma_dir = self.project_path / 'prisma'
        self.prisma_dir.mkdir(parents=True, exist_ok=True)

        # Setup logging
        logging.basicConfig(level=logging.INFO,
                          format='%(asctime)s - %(levelname)s - %(message)s')
        self.logger = logging.getLogger(__name__)

    def generate_schema(self, database: DatabaseType = DatabaseType.POSTGRES,
                       requirements: Optional[str] = None) -> str:
        """Generate Prisma schema from requirements."""
        self.logger.info(f"Generating schema for {database.value}")

        # Generate datasource block
        schema = self._generate_datasource(database)
        schema += "\n\n"

        # Generate client block
        schema += self._generate_client()
        schema += "\n\n"

        # Generate models based on requirements
        if requirements:
            schema += self._parse_requirements_and_generate_models(requirements)
        else:
            # Generate default User model as example
            schema += self._generate_default_models()

        # Save schema
        schema_file = self.prisma_dir / 'schema.prisma'
        with open(schema_file, 'w') as f:
            f.write(schema)

        self.logger.info(f"Schema generated: {schema_file}")
        return str(schema_file)

    def _generate_datasource(self, database: DatabaseType) -> str:
        """Generate datasource block."""
        return f'''datasource db {{
  provider = "{database.value}"
  url      = env("DATABASE_URL")
}}'''

    def _generate_client(self) -> str:
        """Generate generator block."""
        return '''generator client {
  provider = "prisma-client-js"
}'''

    def _generate_default_models(self) -> str:
        """Generate default models as examples."""
        return '''// User model with authentication
model User {
  id        String   @id @default(cuid())
  email     String   @unique
  name      String?
  password  String
  role      Role     @default(USER)
  posts     Post[]
  createdAt DateTime @default(now())
  updatedAt DateTime @updatedAt

  @@index([email])
  @@map("users")
}

// Role enum
enum Role {
  USER
  ADMIN
  MODERATOR
}

// Post model with relationships
model Post {
  id        String   @id @default(cuid())
  title     String
  content   String?  @db.Text
  published Boolean  @default(false)
  author    User     @relation(fields: [authorId], references: [id], onDelete: Cascade)
  authorId  String
  comments  Comment[]
  createdAt DateTime @default(now())
  updatedAt DateTime @updatedAt

  @@index([authorId])
  @@index([published])
  @@map("posts")
}

// Comment model
model Comment {
  id        String   @id @default(cuid())
  content   String   @db.Text
  post      Post     @relation(fields: [postId], references: [id], onDelete: Cascade)
  postId    String
  createdAt DateTime @default(now())

  @@index([postId])
  @@map("comments")
}
'''

    def _parse_requirements_and_generate_models(self, requirements_file: str) -> str:
        """Parse requirements and generate models."""
        req_path = Path(requirements_file)
        if not req_path.exists():
            self.logger.warning(f"Requirements file not found: {requirements_file}")
            return self._generate_default_models()

        # In a real implementation, this would parse the requirements
        # For now, return default models
        return self._generate_default_models()

    def create_migration(self, name: str):
        """Create a new migration."""
        self.logger.info(f"Creating migration: {name}")

        migrations_dir = self.prisma_dir / 'migrations'
        migrations_dir.mkdir(parents=True, exist_ok=True)

        # Generate migration directory name with timestamp
        timestamp = datetime.now().strftime('%Y%m%d%H%M%S')
        migration_dir = migrations_dir / f"{timestamp}_{name}"
        migration_dir.mkdir(parents=True, exist_ok=True)

        # Create migration.sql placeholder
        migration_sql = migration_dir / 'migration.sql'
        with open(migration_sql, 'w') as f:
            f.write(f"-- Migration: {name}\n")
            f.write(f"-- Created at: {datetime.now().isoformat()}\n\n")
            f.write("-- Run: npx prisma migrate dev --name {name}\n")

        self.logger.info(f"Migration created: {migration_dir}")
        print(f"\n✅ Migration created: {migration_dir}")
        print(f"Run: npx prisma migrate dev --name {name}")

    def optimize_queries(self) -> Dict[str, Any]:
        """Analyze and optimize database queries."""
        self.logger.info("Analyzing query performance...")

        optimization_report = {
            'timestamp': datetime.now().isoformat(),
            'recommendations': []
        }

        # Check for missing indexes
        schema_file = self.prisma_dir / 'schema.prisma'
        if schema_file.exists():
            with open(schema_file) as f:
                schema = f.read()

            # Look for foreign keys without indexes
            if '@relation' in schema and '@@index' not in schema:
                optimization_report['recommendations'].append({
                    'type': 'missing_index',
                    'severity': 'high',
                    'description': 'Foreign keys detected without indexes',
                    'suggestion': 'Add @@index directives for all foreign key fields'
                })

            # Check for text fields
            if '@db.Text' in schema:
                optimization_report['recommendations'].append({
                    'type': 'text_performance',
                    'severity': 'medium',
                    'description': 'Text fields detected',
                    'suggestion': 'Consider using full-text search indexes for text fields that are queried'
                })

        # General recommendations
        optimization_report['best_practices'] = [
            {
                'practice': 'Connection Pooling',
                'description': 'Configure appropriate connection pool size',
                'implementation': 'Set connection_limit in DATABASE_URL'
            },
            {
                'practice': 'Query Optimization',
                'description': 'Use select to fetch only needed fields',
                'implementation': 'prisma.user.findMany({ select: { id: true, email: true } })'
            },
            {
                'practice': 'Eager Loading',
                'description': 'Prevent N+1 queries with include',
                'implementation': 'prisma.post.findMany({ include: { author: true } })'
            },
            {
                'practice': 'Pagination',
                'description': 'Always paginate large result sets',
                'implementation': 'Use take and skip for cursor-based pagination'
            }
        ]

        # Save report
        report_file = self.project_path / 'docs' / 'database' / 'optimization-report.json'
        report_file.parent.mkdir(parents=True, exist_ok=True)
        with open(report_file, 'w') as f:
            json.dump(optimization_report, f, indent=2)

        self.logger.info(f"Optimization report saved: {report_file}")
        return optimization_report

    def recommend_indexes(self) -> List[Dict[str, str]]:
        """Generate index recommendations."""
        self.logger.info("Generating index recommendations...")

        recommendations = [
            {
                'table': 'users',
                'field': 'email',
                'type': 'UNIQUE',
                'rationale': 'Email is used for authentication and must be unique'
            },
            {
                'table': 'posts',
                'field': 'authorId',
                'type': 'INDEX',
                'rationale': 'Foreign key for user relationship, frequently queried'
            },
            {
                'table': 'posts',
                'field': 'published',
                'type': 'INDEX',
                'rationale': 'Boolean field used for filtering published posts'
            },
            {
                'table': 'posts',
                'fields': 'published, createdAt',
                'type': 'COMPOSITE_INDEX',
                'rationale': 'Common query pattern: fetch recent published posts'
            },
            {
                'table': 'comments',
                'field': 'postId',
                'type': 'INDEX',
                'rationale': 'Foreign key for post relationship'
            }
        ]

        # Save recommendations
        rec_file = self.project_path / 'docs' / 'database' / 'index-recommendations.json'
        rec_file.parent.mkdir(parents=True, exist_ok=True)
        with open(rec_file, 'w') as f:
            json.dump(recommendations, f, indent=2)

        self.logger.info(f"Index recommendations saved: {rec_file}")
        return recommendations

    def generate_documentation(self):
        """Generate database documentation."""
        docs_dir = self.project_path / 'docs' / 'database'
        docs_dir.mkdir(parents=True, exist_ok=True)

        # Generate schema documentation
        schema_doc = f"""# Database Schema Documentation

**Generated**: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}

## Overview

This database schema uses Prisma ORM with PostgreSQL.

## Models

### User

Stores user information and authentication data.

**Fields:**
- `id` (String, PK): Unique identifier (CUID)
- `email` (String, Unique): User email address
- `name` (String, Optional): User display name
- `password` (String): Hashed password
- `role` (Role): User role (USER, ADMIN, MODERATOR)
- `createdAt` (DateTime): Account creation timestamp
- `updatedAt` (DateTime): Last update timestamp

**Relations:**
- Has many `Post` records

**Indexes:**
- Unique index on `email`

### Post

Stores blog posts and content.

**Fields:**
- `id` (String, PK): Unique identifier (CUID)
- `title` (String): Post title
- `content` (Text, Optional): Post content
- `published` (Boolean): Publication status
- `authorId` (String, FK): Reference to User
- `createdAt` (DateTime): Post creation timestamp
- `updatedAt` (DateTime): Last update timestamp

**Relations:**
- Belongs to `User` (author)
- Has many `Comment` records

**Indexes:**
- Index on `authorId`
- Index on `published`

### Comment

Stores comments on posts.

**Fields:**
- `id` (String, PK): Unique identifier (CUID)
- `content` (Text): Comment content
- `postId` (String, FK): Reference to Post
- `createdAt` (DateTime): Comment creation timestamp

**Relations:**
- Belongs to `Post`

**Indexes:**
- Index on `postId`

## Best Practices

### Migrations

1. Always create migrations in development:
   ```bash
   npx prisma migrate dev --name descriptive_name
   ```

2. Review generated SQL before applying:
   ```bash
   cat prisma/migrations/*/migration.sql
   ```

3. Apply migrations in production:
   ```bash
   npx prisma migrate deploy
   ```

### Query Optimization

1. Use `select` to fetch only needed fields
2. Use `include` for eager loading relationships
3. Implement pagination for large datasets
4. Add indexes for frequently queried fields

### Connection Management

1. Use connection pooling
2. Set appropriate `connection_limit`
3. Close connections properly
4. Use prepared statements (Prisma does this automatically)
"""

        schema_doc_file = docs_dir / 'schema.md'
        with open(schema_doc_file, 'w') as f:
            f.write(schema_doc)

        self.logger.info(f"Documentation generated: {schema_doc_file}")
        print(f"✅ Documentation generated: {schema_doc_file}")


def main():
    """Main entry point."""
    parser = argparse.ArgumentParser(description='Database Migration Tool')
    parser.add_argument('project_path', help='Path to project directory')
    parser.add_argument('--generate-schema', action='store_true', help='Generate Prisma schema')
    parser.add_argument('--database', default='postgresql', choices=['postgresql', 'mysql', 'mongodb', 'sqlite'],
                       help='Database type')
    parser.add_argument('--requirements', help='Requirements file path')
    parser.add_argument('--create-migration', help='Create migration with given name')
    parser.add_argument('--optimize', action='store_true', help='Analyze and optimize queries')
    parser.add_argument('--recommend-indexes', action='store_true', help='Generate index recommendations')
    parser.add_argument('--json', action='store_true', help='Output JSON')
    parser.add_argument('--context-file', help='Load context from orchestrator')

    args = parser.parse_args()

    tool = MigrationTool(args.project_path)

    # Load orchestrator context if provided
    if args.context_file:
        with open(args.context_file) as f:
            context = json.load(f)
            # Could use context to inform schema generation

    if args.generate_schema:
        db_type = DatabaseType(args.database)
        schema_file = tool.generate_schema(db_type, args.requirements)
        print(f"✅ Schema generated: {schema_file}")
        print("Next steps:")
        print("1. Review schema.prisma")
        print("2. Run: npx prisma generate")
        print("3. Run: npx prisma migrate dev --name initial")
        tool.generate_documentation()

    elif args.create_migration:
        tool.create_migration(args.create_migration)

    elif args.optimize:
        report = tool.optimize_queries()
        if args.json:
            print(json.dumps(report, indent=2))
        else:
            print("\n✅ Optimization Analysis Complete")
            print(f"\nRecommendations: {len(report['recommendations'])}")
            for rec in report['recommendations']:
                print(f"\n{rec['type'].upper()} ({rec['severity']})")
                print(f"  {rec['description']}")
                print(f"  → {rec['suggestion']}")

    elif args.recommend_indexes:
        recommendations = tool.recommend_indexes()
        if args.json:
            print(json.dumps(recommendations, indent=2))
        else:
            print("\n✅ Index Recommendations\n")
            for rec in recommendations:
                table = rec['table']
                field = rec.get('field', rec.get('fields'))
                print(f"{table}.{field} ({rec['type']})")
                print(f"  → {rec['rationale']}\n")

    else:
        print("Please specify an operation:")
        print("  --generate-schema    Generate Prisma schema")
        print("  --create-migration   Create new migration")
        print("  --optimize           Analyze query performance")
        print("  --recommend-indexes  Get index recommendations")


if __name__ == '__main__':
    main()
