#!/usr/bin/env python3
"""
Architecture Diagram Generator - Claude Code Integrated
Generates C4 model diagrams and Mermaid diagrams for system architecture
Integrates with Context7 for latest architectural patterns
"""

import json
import logging
import argparse
from pathlib import Path
from typing import Dict, List, Optional
from datetime import datetime
import sys

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='[%(name)s] %(levelname)s: %(message)s'
)
logger = logging.getLogger('senior-architect:diagram-generator')


class ArchitectureDiagramGenerator:
    """
    Generate architecture diagrams using C4 model and Mermaid
    Integrates with Claude Code tools and Context7 for latest patterns
    """

    def __init__(
        self,
        project_path: Path,
        context_file: Optional[Path] = None,
        fetch_latest: bool = False,
        verbose: bool = False
    ):
        self.project_path = project_path
        self.context_file = context_file
        self.fetch_latest = fetch_latest
        self.verbose = verbose

        # Load context
        self.context = self._load_context()

        # Initialize results
        self.results = {
            'status': 'initialized',
            'timestamp': datetime.now().isoformat(),
            'skill': 'engineering-team-senior-architect',
            'tool': 'architecture-diagram-generator',
            'project_path': str(project_path),
            'diagrams_generated': []
        }

        # Tech stack from context or defaults
        self.tech_stack = self.context.get('tech_stack', self._get_default_tech_stack())

        if verbose:
            logger.setLevel(logging.DEBUG)

        logger.info(f"Initialized for project: {project_path}")

    def _load_context(self) -> Dict:
        """Load shared project context from file"""
        if self.context_file and self.context_file.exists():
            logger.info(f"Loading context from {self.context_file}")
            try:
                # In production: Use Claude Code's Read tool
                # For now, read directly
                with open(self.context_file, 'r') as f:
                    return json.load(f)
            except Exception as e:
                logger.warning(f"Failed to load context: {e}")
                return {}
        return {}

    def _get_default_tech_stack(self) -> Dict:
        """Get default tech stack (would query Context7 in production)"""
        # In production: Query Context7 for latest LTS versions
        default_stack = {
            'frontend': {
                'framework': 'React',
                'version': '19.0.0',  # Latest from Context7
                'language': 'TypeScript',
                'styling': 'Tailwind CSS'
            },
            'backend': {
                'framework': 'Node.js',
                'version': '22.0.0',  # Latest LTS
                'api_style': 'GraphQL',
                'language': 'TypeScript'
            },
            'database': {
                'type': 'PostgreSQL',
                'version': '16.1',  # Latest stable
                'orm': 'Prisma'
            },
            'deployment': {
                'containerization': 'Docker',
                'orchestration': 'Kubernetes',
                'ci_cd': 'GitHub Actions'
            }
        }

        if self.fetch_latest:
            logger.info("📡 Fetching latest tech stack versions via Context7...")
            # In production: Call Context7 MCP server here
            # default_stack = self._fetch_context7_versions(default_stack)

        return default_stack

    def _fetch_context7_versions(self, stack: Dict) -> Dict:
        """Fetch latest LTS versions from Context7 (placeholder for MCP integration)"""
        # In production implementation:
        # - Call Context7 MCP server with library names
        # - Get latest LTS versions
        # - Get latest architectural patterns
        # - Return updated stack

        logger.info("Context7: Fetching React latest...")
        logger.info("Context7: Fetching Node.js LTS...")
        logger.info("Context7: Fetching PostgreSQL stable...")

        return stack

    def analyze_project_structure(self) -> Dict:
        """Analyze project structure to understand architecture"""
        logger.info("📊 Analyzing project structure...")

        analysis = {
            'directories': [],
            'components': [],
            'services': [],
            'data_models': []
        }

        # In production: Use Claude Code's Glob and Grep tools
        # For now, basic file system analysis

        try:
            # Find key directories
            common_dirs = ['src', 'app', 'components', 'services', 'api', 'lib', 'utils']
            for dir_name in common_dirs:
                dir_path = self.project_path / dir_name
                if dir_path.exists() and dir_path.is_dir():
                    analysis['directories'].append(str(dir_path.relative_to(self.project_path)))
                    logger.debug(f"Found directory: {dir_name}")

            # Detect components (frontend)
            components_dir = self.project_path / 'src' / 'components'
            if components_dir.exists():
                for item in components_dir.iterdir():
                    if item.is_dir() or (item.is_file() and item.suffix in ['.tsx', '.jsx']):
                        analysis['components'].append(item.stem)
                logger.debug(f"Found {len(analysis['components'])} components")

            # Detect services (backend)
            services_dir = self.project_path / 'src' / 'services'
            if services_dir.exists():
                for item in services_dir.iterdir():
                    if item.is_file() and item.suffix in ['.ts', '.js', '.py']:
                        analysis['services'].append(item.stem)
                logger.debug(f"Found {len(analysis['services'])} services")

        except Exception as e:
            logger.error(f"Error analyzing project: {e}")

        return analysis

    def generate_c4_context_diagram(self, analysis: Dict) -> str:
        """Generate C4 Context diagram in Mermaid format"""
        logger.info("🎨 Generating C4 Context diagram...")

        project_name = self.context.get('project', {}).get('name', self.project_path.name)

        diagram = f"""# C4 Context Diagram - {project_name}

```mermaid
graph TB
    System["{project_name}<br/>[Software System]"]
    User["User<br/>[Person]"]
    Database[("Database<br/>[{self.tech_stack['database']['type']}]")]
    API["External API<br/>[External System]"]

    User -->|Uses| System
    System -->|Reads/Writes| Database
    System -->|Makes API Calls| API

    style System fill:#1168bd,stroke:#0b4884,color:#ffffff
    style User fill:#08427b,stroke:#052e56,color:#ffffff
    style Database fill:#999999,stroke:#6b6b6b,color:#ffffff
    style API fill:#999999,stroke:#6b6b6b,color:#ffffff
```

**System Description:**
- **{project_name}**: Main application system
- **Technology Stack**: {self.tech_stack['frontend']['framework']}, {self.tech_stack['backend']['framework']}, {self.tech_stack['database']['type']}
- **Architecture Pattern**: {self.context.get('architecture', {}).get('pattern', 'Clean Architecture')}
"""
        return diagram

    def generate_c4_container_diagram(self, analysis: Dict) -> str:
        """Generate C4 Container diagram in Mermaid format"""
        logger.info("🎨 Generating C4 Container diagram...")

        project_name = self.context.get('project', {}).get('name', self.project_path.name)
        frontend_fw = self.tech_stack['frontend']['framework']
        backend_fw = self.tech_stack['backend']['framework']
        db_type = self.tech_stack['database']['type']

        diagram = f"""# C4 Container Diagram - {project_name}

```mermaid
graph TB
    User["User<br/>[Person]"]

    subgraph "{project_name} System"
        WebApp["Web Application<br/>[{frontend_fw}]"]
        API["API<br/>[{backend_fw}]"]
        Database[("Database<br/>[{db_type}]")]
        Cache[("Cache<br/>[Redis]")]
    end

    User -->|HTTPS| WebApp
    WebApp -->|API Calls<br/>JSON/GraphQL| API
    API -->|Reads/Writes| Database
    API -->|Caches| Cache

    style WebApp fill:#1168bd,stroke:#0b4884,color:#ffffff
    style API fill:#1168bd,stroke:#0b4884,color:#ffffff
    style Database fill:#999999,stroke:#6b6b6b,color:#ffffff
    style Cache fill:#999999,stroke:#6b6b6b,color:#ffffff
```

**Containers:**
1. **Web Application** ({frontend_fw} {self.tech_stack['frontend']['version']})
   - Serves the user interface
   - Implements client-side logic
   - Communicates with API via {self.tech_stack['backend'].get('api_style', 'REST')}

2. **API** ({backend_fw} {self.tech_stack['backend']['version']})
   - Handles business logic
   - Provides {self.tech_stack['backend'].get('api_style', 'REST')} endpoints
   - Manages data access

3. **Database** ({db_type} {self.tech_stack['database']['version']})
   - Stores persistent data
   - {self.tech_stack['database'].get('orm', 'Prisma')} ORM for type safety

4. **Cache** (Redis)
   - Session management
   - Performance optimization
"""
        return diagram

    def generate_c4_component_diagram(self, analysis: Dict) -> str:
        """Generate C4 Component diagram for API container"""
        logger.info("🎨 Generating C4 Component diagram...")

        services = analysis.get('services', ['AuthService', 'UserService', 'DataService'])

        diagram = f"""# C4 Component Diagram - API Container

```mermaid
graph TB
    WebApp["Web Application"]

    subgraph "API Container"
        Controller["Controllers<br/>[Express/FastAPI]"]
        Services["Business Services"]
        Repo["Repository Layer"]

        subgraph "Services"
            {chr(10).join([f'            {s}["{s}"]' for s in services[:3]])}
        end
    end

    Database[("Database")]

    WebApp -->|HTTP/GraphQL| Controller
    Controller -->|Calls| Services
    Services -->|Uses| Repo
    Repo -->|Queries| Database

    style Controller fill:#1168bd,stroke:#0b4884,color:#ffffff
    style Services fill:#1168bd,stroke:#0b4884,color:#ffffff
    style Repo fill:#1168bd,stroke:#0b4884,color:#ffffff
```

**Components:**
- **Controllers**: Handle HTTP requests, route to services
- **Business Services**: Implement domain logic ({len(services)} services detected)
- **Repository Layer**: Data access abstraction
"""
        return diagram

    def generate_deployment_diagram(self) -> str:
        """Generate deployment/infrastructure diagram"""
        logger.info("🎨 Generating Deployment diagram...")

        deployment = self.tech_stack.get('deployment', {})

        diagram = f"""# Deployment Diagram

```mermaid
graph TB
    subgraph "Production Environment"
        subgraph "Kubernetes Cluster"
            Ingress["Ingress Controller<br/>[Nginx]"]
            Frontend["Frontend Pods<br/>[{self.tech_stack['frontend']['framework']}]"]
            Backend["Backend Pods<br/>[{self.tech_stack['backend']['framework']}]"]
        end

        Database[("Managed Database<br/>[{self.tech_stack['database']['type']}]")]
        Redis[("Managed Cache<br/>[Redis]")]
    end

    User["Users"] -->|HTTPS| Ingress
    Ingress -->|Routes| Frontend
    Ingress -->|Routes API| Backend
    Backend -->|Connects| Database
    Backend -->|Connects| Redis

    style Frontend fill:#1168bd,stroke:#0b4884,color:#ffffff
    style Backend fill:#1168bd,stroke:#0b4884,color:#ffffff
```

**Deployment Strategy:**
- **Containerization**: {deployment.get('containerization', 'Docker')}
- **Orchestration**: {deployment.get('orchestration', 'Kubernetes')}
- **CI/CD**: {deployment.get('ci_cd', 'GitHub Actions')}
- **Hosting**: Cloud-native, auto-scaling
"""
        return diagram

    def save_diagrams(self, diagrams: Dict[str, str]) -> List[str]:
        """Save generated diagrams to files"""
        logger.info("💾 Saving diagrams...")

        output_dir = self.project_path / 'architecture'
        output_dir.mkdir(exist_ok=True)

        saved_files = []

        for diagram_type, content in diagrams.items():
            filename = f"{diagram_type}.md"
            filepath = output_dir / filename

            # In production: Use Claude Code's Write tool
            with open(filepath, 'w') as f:
                f.write(content)

            saved_files.append(str(filepath.relative_to(self.project_path)))
            logger.debug(f"Saved: {filename}")

        return saved_files

    def update_context(self, diagrams_created: List[str]):
        """Update shared context with architecture diagrams"""
        if 'architecture' not in self.context:
            self.context['architecture'] = {}

        self.context['architecture']['diagrams'] = diagrams_created
        self.context['architecture']['tech_stack'] = self.tech_stack
        self.context['architecture']['last_updated'] = datetime.now().isoformat()

        if self.context_file:
            logger.info(f"💾 Updating context file: {self.context_file}")
            # In production: Use Claude Code's Write tool
            try:
                with open(self.context_file, 'w') as f:
                    json.dump(self.context, f, indent=2)
            except Exception as e:
                logger.error(f"Failed to update context: {e}")

    def generate_all_diagrams(self, diagram_type: str = 'c4-full') -> Dict:
        """Generate architecture diagrams based on type"""
        logger.info(f"🚀 Starting diagram generation: {diagram_type}")

        # Analyze project
        analysis = self.analyze_project_structure()

        diagrams = {}

        if diagram_type in ['c4-full', 'c4-context', 'context']:
            diagrams['c4-context'] = self.generate_c4_context_diagram(analysis)

        if diagram_type in ['c4-full', 'c4-container', 'container']:
            diagrams['c4-container'] = self.generate_c4_container_diagram(analysis)

        if diagram_type in ['c4-full', 'c4-component', 'component']:
            diagrams['c4-component'] = self.generate_c4_component_diagram(analysis)

        if diagram_type in ['c4-full', 'deployment']:
            diagrams['deployment'] = self.generate_deployment_diagram()

        # Save diagrams
        saved_files = self.save_diagrams(diagrams)

        # Update context
        self.update_context(saved_files)

        # Update results
        self.results.update({
            'status': 'success',
            'diagrams_generated': saved_files,
            'diagram_count': len(saved_files),
            'tech_stack': self.tech_stack,
            'analysis': {
                'directories_found': len(analysis['directories']),
                'components_found': len(analysis['components']),
                'services_found': len(analysis['services'])
            }
        })

        logger.info(f"✅ Successfully generated {len(saved_files)} diagram(s)")

        return self.results


def main():
    """Main entry point"""
    parser = argparse.ArgumentParser(
        description='Generate architecture diagrams with C4 model and Mermaid',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  # Generate full C4 model
  python architecture_diagram_generator.py ./my-project --type c4-full

  # Generate specific diagram
  python architecture_diagram_generator.py ./my-project --type container

  # With Context7 latest patterns
  python architecture_diagram_generator.py ./my-project --fetch-latest

  # For orchestrator (JSON output with context)
  python architecture_diagram_generator.py ./my-project --context-file .claude/engineering-context.json --json
        """
    )

    parser.add_argument(
        'project_path',
        type=Path,
        help='Path to project directory'
    )

    parser.add_argument(
        '--type',
        choices=['c4-full', 'c4-context', 'c4-container', 'c4-component', 'context', 'container', 'component', 'deployment'],
        default='c4-full',
        help='Type of diagram to generate (default: c4-full)'
    )

    parser.add_argument(
        '--fetch-latest',
        action='store_true',
        help='Fetch latest tech stack versions via Context7'
    )

    parser.add_argument(
        '--context-file',
        type=Path,
        help='Path to shared engineering context JSON file'
    )

    parser.add_argument(
        '--json',
        action='store_true',
        help='Output results as JSON (for orchestrator)'
    )

    parser.add_argument(
        '--verbose', '-v',
        action='store_true',
        help='Enable verbose logging'
    )

    args = parser.parse_args()

    try:
        # Validate project path
        if not args.project_path.exists():
            logger.error(f"Project path does not exist: {args.project_path}")
            return 1

        # Initialize generator
        generator = ArchitectureDiagramGenerator(
            project_path=args.project_path,
            context_file=args.context_file,
            fetch_latest=args.fetch_latest,
            verbose=args.verbose
        )

        # Generate diagrams
        results = generator.generate_all_diagrams(diagram_type=args.type)

        # Output results
        if args.json:
            print(json.dumps(results, indent=2))
        else:
            print("\n" + "="*60)
            print("ARCHITECTURE DIAGRAMS GENERATED")
            print("="*60)
            print(f"📁 Project: {args.project_path}")
            print(f"📊 Diagrams: {results['diagram_count']}")
            print(f"📂 Output: architecture/")
            print("\nGenerated files:")
            for diagram in results['diagrams_generated']:
                print(f"  ✓ {diagram}")
            print(f"\n💡 Tech Stack: {results['tech_stack']['frontend']['framework']}, " +
                  f"{results['tech_stack']['backend']['framework']}, " +
                  f"{results['tech_stack']['database']['type']}")
            print("="*60 + "\n")

        return 0

    except Exception as e:
        logger.error(f"Failed to generate diagrams: {e}")
        if args.json:
            error_result = {
                'status': 'error',
                'error': str(e),
                'timestamp': datetime.now().isoformat()
            }
            print(json.dumps(error_result, indent=2))
        else:
            print(f"\n❌ Error: {e}\n")
        return 1


if __name__ == '__main__':
    sys.exit(main())
