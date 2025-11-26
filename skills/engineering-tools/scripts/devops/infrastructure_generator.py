#!/usr/bin/env python3
"""
Infrastructure Generator for Engineering Team - Senior DevOps
Generates Infrastructure as Code for Docker, Kubernetes, Terraform, and monitoring.
"""

import os
import json
import argparse
from pathlib import Path
from typing import Dict, List, Any, Optional
from datetime import datetime


class InfrastructureGenerator:
    """Generate Infrastructure as Code for modern cloud-native applications."""

    FRAMEWORK_VERSIONS = {
        'docker': '24.0.7',
        'kubernetes': '1.28.0',
        'terraform': '1.6.0',
        'helm': '3.13.0',
        'istio': '1.20.0',
        'prometheus': '2.47.0',
        'grafana': '10.2.0',
        'nginx': '1.25.0',
    }

    # Service port mappings
    DEFAULT_PORTS = {
        'frontend': 3000,
        'backend': 4000,
        'api': 4000,
        'postgres': 5432,
        'mysql': 3306,
        'mongodb': 27017,
        'redis': 6379,
        'rabbitmq': 5672,
        'prometheus': 9090,
        'grafana': 3000,
    }

    def __init__(
        self,
        project_path: str,
        context_file: Optional[str] = None,
        fetch_latest: bool = False,
        verbose: bool = False
    ):
        self.project_path = Path(project_path).resolve()
        self.verbose = verbose
        self.context = self._load_context(context_file) if context_file else {}

        # Context7 integration for latest versions
        if fetch_latest:
            self.versions = self._fetch_context7_versions()
        else:
            self.versions = self.FRAMEWORK_VERSIONS.copy()

    def _load_context(self, context_file: str) -> Dict[str, Any]:
        """Load context from orchestrator or previous skills."""
        try:
            with open(context_file, 'r') as f:
                return json.load(f)
        except Exception as e:
            if self.verbose:
                print(f"Warning: Could not load context file: {e}")
            return {}

    def _fetch_context7_versions(self) -> Dict[str, str]:
        """
        Fetch latest infrastructure tool versions from Context7 MCP server.

        Context7 Query Example:
        - resolve-library-id: "kubernetes"
        - get-library-docs: "/kubernetes/kubernetes", topic="version"
        """
        # TODO: Implement actual Context7 MCP integration when available
        return self.FRAMEWORK_VERSIONS.copy()

    def detect_services(self) -> List[Dict[str, Any]]:
        """Detect services in the project."""
        services = []

        # Check for monorepo structure
        apps_dir = self.project_path / 'apps'
        if apps_dir.exists():
            for service_dir in apps_dir.iterdir():
                if service_dir.is_dir():
                    service_info = self._analyze_service(service_dir)
                    if service_info:
                        services.append(service_info)
        else:
            # Check for single service
            service_info = self._analyze_service(self.project_path)
            if service_info:
                services.append(service_info)

        return services

    def _analyze_service(self, service_dir: Path) -> Optional[Dict[str, Any]]:
        """Analyze a service directory to determine its type and dependencies."""
        if not service_dir.is_dir():
            return None

        service_name = service_dir.name
        service_type = 'unknown'
        runtime = 'node'
        dependencies = []

        # Check for package.json (Node.js)
        if (service_dir / 'package.json').exists():
            try:
                with open(service_dir / 'package.json') as f:
                    pkg = json.load(f)
                    deps = pkg.get('dependencies', {})

                    if 'next' in deps or 'react' in deps:
                        service_type = 'frontend'
                    elif '@nestjs/core' in deps or 'express' in deps:
                        service_type = 'backend'

                    # Check for database dependencies
                    if 'pg' in deps or 'postgres' in deps:
                        dependencies.append('postgres')
                    if 'mysql' in deps or 'mysql2' in deps:
                        dependencies.append('mysql')
                    if 'mongodb' in deps:
                        dependencies.append('mongodb')
                    if 'redis' in deps or 'ioredis' in deps:
                        dependencies.append('redis')

            except:
                pass

        # Check for Python files
        elif (service_dir / 'pyproject.toml').exists() or (service_dir / 'requirements.txt').exists():
            runtime = 'python'
            service_type = 'backend'

        # Check for Go files
        elif (service_dir / 'go.mod').exists():
            runtime = 'go'
            service_type = 'backend'

        return {
            'name': service_name,
            'type': service_type,
            'runtime': runtime,
            'path': str(service_dir),
            'dependencies': dependencies,
            'port': self.DEFAULT_PORTS.get(service_name, 8080),
        }

    def generate_docker(
        self,
        services: Optional[List[str]] = None,
        development: bool = True,
        production: bool = True
    ) -> Dict[str, str]:
        """Generate Docker infrastructure."""
        detected_services = self.detect_services()

        if services:
            detected_services = [s for s in detected_services if s['name'] in services]

        files = {}

        # Generate Dockerfiles for each service
        for service in detected_services:
            # Development Dockerfile
            if development:
                dockerfile_dev = self._generate_dockerfile(service, environment='development')
                files[f"{service['name']}/Dockerfile.dev"] = dockerfile_dev

            # Production Dockerfile
            if production:
                dockerfile_prod = self._generate_dockerfile(service, environment='production')
                files[f"{service['name']}/Dockerfile"] = dockerfile_prod

            # .dockerignore
            files[f"{service['name']}/.dockerignore"] = self._generate_dockerignore(service)

        # Generate docker-compose for development
        if development:
            files['docker-compose.yml'] = self._generate_docker_compose(detected_services, environment='development')

        # Generate docker-compose for production
        if production:
            files['docker-compose.prod.yml'] = self._generate_docker_compose(detected_services, environment='production')

        return files

    def _generate_dockerfile(self, service: Dict[str, Any], environment: str) -> str:
        """Generate Dockerfile for a service."""
        runtime = service['runtime']

        if runtime == 'node':
            return self._generate_node_dockerfile(service, environment)
        elif runtime == 'python':
            return self._generate_python_dockerfile(service, environment)
        elif runtime == 'go':
            return self._generate_go_dockerfile(service, environment)

        return ""

    def _generate_node_dockerfile(self, service: Dict[str, Any], environment: str) -> str:
        """Generate Node.js Dockerfile."""
        is_dev = environment == 'development'
        service_type = service['type']

        if is_dev:
            return f"""# Development Dockerfile for {service['name']}
FROM node:22-alpine

WORKDIR /app

# Install dependencies
COPY package*.json ./
RUN npm install

# Copy source code
COPY . .

# Expose port
EXPOSE {service['port']}

# Health check
HEALTHCHECK --interval=30s --timeout=3s --start-period=40s --retries=3 \\
  CMD node healthcheck.js

# Start development server
CMD ["npm", "run", "dev"]
"""
        else:
            # Production multi-stage build
            if service_type == 'frontend':
                return f"""# Production Dockerfile for {service['name']} (Frontend)
# Stage 1: Dependencies
FROM node:22-alpine AS deps
WORKDIR /app
COPY package*.json ./
RUN npm ci --only=production

# Stage 2: Builder
FROM node:22-alpine AS builder
WORKDIR /app
COPY package*.json ./
RUN npm ci
COPY . .
RUN npm run build

# Stage 3: Runner
FROM node:22-alpine AS runner
WORKDIR /app

ENV NODE_ENV=production

# Create non-root user
RUN addgroup --system --gid 1001 nodejs
RUN adduser --system --uid 1001 nextjs

# Copy built assets
COPY --from=builder /app/public ./public
COPY --from=builder --chown=nextjs:nodejs /app/.next/standalone ./
COPY --from=builder --chown=nextjs:nodejs /app/.next/static ./.next/static

USER nextjs

EXPOSE {service['port']}

ENV PORT {service['port']}

# Health check
HEALTHCHECK --interval=30s --timeout=3s --start-period=40s --retries=3 \\
  CMD wget --no-verbose --tries=1 --spider http://localhost:{service['port']}/api/health || exit 1

CMD ["node", "server.js"]
"""
            else:
                return f"""# Production Dockerfile for {service['name']} (Backend)
# Stage 1: Dependencies
FROM node:22-alpine AS deps
WORKDIR /app
COPY package*.json ./
RUN npm ci --only=production

# Stage 2: Builder
FROM node:22-alpine AS builder
WORKDIR /app
COPY package*.json ./
RUN npm ci
COPY . .
RUN npm run build

# Stage 3: Runner
FROM node:22-alpine AS runner
WORKDIR /app

ENV NODE_ENV=production

# Create non-root user
RUN addgroup --system --gid 1001 nodejs
RUN adduser --system --uid 1001 appuser

# Copy dependencies and built code
COPY --from=deps /app/node_modules ./node_modules
COPY --from=builder /app/dist ./dist
COPY package*.json ./

USER appuser

EXPOSE {service['port']}

# Health check
HEALTHCHECK --interval=30s --timeout=3s --start-period=40s --retries=3 \\
  CMD wget --no-verbose --tries=1 --spider http://localhost:{service['port']}/health || exit 1

CMD ["node", "dist/main.js"]
"""

    def _generate_python_dockerfile(self, service: Dict[str, Any], environment: str) -> str:
        """Generate Python Dockerfile."""
        is_dev = environment == 'development'

        if is_dev:
            return f"""# Development Dockerfile for {service['name']}
FROM python:3.12-slim

WORKDIR /app

# Install dependencies
COPY requirements.txt ./
RUN pip install --no-cache-dir -r requirements.txt

# Copy source code
COPY . .

# Expose port
EXPOSE {service['port']}

# Health check
HEALTHCHECK --interval=30s --timeout=3s --start-period=40s --retries=3 \\
  CMD python healthcheck.py

# Start development server
CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "{service['port']}", "--reload"]
"""
        else:
            return f"""# Production Dockerfile for {service['name']}
# Stage 1: Builder
FROM python:3.12-slim AS builder

WORKDIR /app

# Install dependencies
COPY requirements.txt ./
RUN pip install --no-cache-dir --user -r requirements.txt

# Stage 2: Runner
FROM python:3.12-slim AS runner

WORKDIR /app

# Create non-root user
RUN useradd --create-home --shell /bin/bash appuser

# Copy dependencies from builder
COPY --from=builder /root/.local /home/appuser/.local

# Copy source code
COPY . .

# Set ownership
RUN chown -R appuser:appuser /app

USER appuser

# Update PATH
ENV PATH=/home/appuser/.local/bin:$PATH

EXPOSE {service['port']}

# Health check
HEALTHCHECK --interval=30s --timeout=3s --start-period=40s --retries=3 \\
  CMD python healthcheck.py

CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "{service['port']}"]
"""

    def _generate_go_dockerfile(self, service: Dict[str, Any], environment: str) -> str:
        """Generate Go Dockerfile."""
        return f"""# Production Dockerfile for {service['name']} (Go)
# Stage 1: Builder
FROM golang:1.21-alpine AS builder

WORKDIR /app

# Copy go mod files
COPY go.mod go.sum ./
RUN go mod download

# Copy source code
COPY . .

# Build binary
RUN CGO_ENABLED=0 GOOS=linux go build -a -installsuffix cgo -o main .

# Stage 2: Runner
FROM alpine:latest

RUN apk --no-cache add ca-certificates

WORKDIR /root/

# Copy binary from builder
COPY --from=builder /app/main .

EXPOSE {service['port']}

# Health check
HEALTHCHECK --interval=30s --timeout=3s --start-period=40s --retries=3 \\
  CMD wget --no-verbose --tries=1 --spider http://localhost:{service['port']}/health || exit 1

CMD ["./main"]
"""

    def _generate_dockerignore(self, service: Dict[str, Any]) -> str:
        """Generate .dockerignore file."""
        return """# Dependencies
node_modules/
__pycache__/
*.pyc
*.pyo
*.pyd
.Python
env/
venv/

# Testing
coverage/
.nyc_output/
*.test
*.spec

# Build artifacts
dist/
build/
.next/
out/

# IDE
.vscode/
.idea/
*.swp
*.swo

# OS
.DS_Store
Thumbs.db

# Logs
logs/
*.log

# Environment
.env
.env.local
.env.*.local

# Git
.git/
.gitignore
"""

    def _generate_docker_compose(self, services: List[Dict[str, Any]], environment: str) -> str:
        """Generate docker-compose.yml."""
        is_dev = environment == 'development'

        compose = f"""version: '3.8'

services:
"""

        # Add application services
        for service in services:
            dockerfile = 'Dockerfile.dev' if is_dev else 'Dockerfile'
            compose += f"""
  {service['name']}:
    build:
      context: ./{service['name']}
      dockerfile: {dockerfile}
    ports:
      - "{service['port']}:{service['port']}"
    environment:
      - NODE_ENV={'development' if is_dev else 'production'}
      - PORT={service['port']}
"""

            # Add volume mounts for development
            if is_dev:
                compose += f"""    volumes:
      - ./{service['name']}:/app
      - /app/node_modules
"""

            # Add dependencies
            if service['dependencies']:
                compose += f"""    depends_on:
"""
                for dep in service['dependencies']:
                    compose += f"""      - {dep}
"""

            # Add health check
            compose += f"""    healthcheck:
      test: ["CMD", "wget", "--no-verbose", "--tries=1", "--spider", "http://localhost:{service['port']}/health"]
      interval: 30s
      timeout: 3s
      retries: 3
      start_period: 40s
"""

            # Add resource limits for production
            if not is_dev:
                compose += f"""    deploy:
      resources:
        limits:
          cpus: '1'
          memory: 512M
        reservations:
          cpus: '0.5'
          memory: 256M
"""

        # Add database services if needed
        unique_deps = set()
        for service in services:
            unique_deps.update(service['dependencies'])

        for dep in unique_deps:
            if dep == 'postgres':
                compose += """
  postgres:
    image: postgres:16.1-alpine
    environment:
      - POSTGRES_USER=postgres
      - POSTGRES_PASSWORD=postgres
      - POSTGRES_DB=app
    ports:
      - "5432:5432"
    volumes:
      - postgres_data:/var/lib/postgresql/data
    healthcheck:
      test: ["CMD-SHELL", "pg_isready -U postgres"]
      interval: 10s
      timeout: 5s
      retries: 5
"""

            elif dep == 'redis':
                compose += """
  redis:
    image: redis:7.2-alpine
    ports:
      - "6379:6379"
    volumes:
      - redis_data:/data
    healthcheck:
      test: ["CMD", "redis-cli", "ping"]
      interval: 10s
      timeout: 3s
      retries: 5
"""

            elif dep == 'mongodb':
                compose += """
  mongodb:
    image: mongo:7.0
    environment:
      - MONGO_INITDB_ROOT_USERNAME=admin
      - MONGO_INITDB_ROOT_PASSWORD=admin
    ports:
      - "27017:27017"
    volumes:
      - mongodb_data:/data/db
    healthcheck:
      test: ["CMD", "mongosh", "--eval", "db.adminCommand('ping')"]
      interval: 10s
      timeout: 3s
      retries: 5
"""

        # Add volumes section
        if unique_deps:
            compose += """
volumes:
"""
            for dep in unique_deps:
                compose += f"""  {dep}_data:
"""

        return compose

    def generate_kubernetes(
        self,
        services: Optional[List[str]] = None,
        replicas: int = 3,
        namespace: str = 'default',
        enable_hpa: bool = False,
        enable_ingress: bool = True
    ) -> Dict[str, str]:
        """Generate Kubernetes manifests."""
        detected_services = self.detect_services()

        if services:
            detected_services = [s for s in detected_services if s['name'] in services]

        files = {}

        # Generate namespace
        files['00-namespace.yaml'] = self._generate_k8s_namespace(namespace)

        # Generate manifests for each service
        for service in detected_services:
            # Deployment
            files[f"deployments/{service['name']}-deployment.yaml"] = self._generate_k8s_deployment(
                service, replicas, namespace
            )

            # Service
            files[f"services/{service['name']}-service.yaml"] = self._generate_k8s_service(
                service, namespace
            )

            # HPA (Horizontal Pod Autoscaler)
            if enable_hpa:
                files[f"hpa/{service['name']}-hpa.yaml"] = self._generate_k8s_hpa(
                    service, namespace
                )

        # Generate Ingress
        if enable_ingress:
            files['ingress/ingress.yaml'] = self._generate_k8s_ingress(
                detected_services, namespace
            )

        # Generate ConfigMap
        files['configmaps/app-config.yaml'] = self._generate_k8s_configmap(namespace)

        return files

    def _generate_k8s_namespace(self, namespace: str) -> str:
        """Generate Kubernetes namespace."""
        return f"""apiVersion: v1
kind: Namespace
metadata:
  name: {namespace}
"""

    def _generate_k8s_deployment(self, service: Dict[str, Any], replicas: int, namespace: str) -> str:
        """Generate Kubernetes Deployment."""
        return f"""apiVersion: apps/v1
kind: Deployment
metadata:
  name: {service['name']}
  namespace: {namespace}
  labels:
    app: {service['name']}
    tier: {service['type']}
spec:
  replicas: {replicas}
  selector:
    matchLabels:
      app: {service['name']}
  strategy:
    type: RollingUpdate
    rollingUpdate:
      maxSurge: 1
      maxUnavailable: 0
  template:
    metadata:
      labels:
        app: {service['name']}
        tier: {service['type']}
    spec:
      containers:
      - name: {service['name']}
        image: {service['name']}:latest
        imagePullPolicy: Always
        ports:
        - containerPort: {service['port']}
          name: http
          protocol: TCP
        env:
        - name: NODE_ENV
          value: "production"
        - name: PORT
          value: "{service['port']}"
        resources:
          requests:
            cpu: 100m
            memory: 128Mi
          limits:
            cpu: 500m
            memory: 512Mi
        livenessProbe:
          httpGet:
            path: /health
            port: {service['port']}
          initialDelaySeconds: 30
          periodSeconds: 10
          timeoutSeconds: 3
          failureThreshold: 3
        readinessProbe:
          httpGet:
            path: /health
            port: {service['port']}
          initialDelaySeconds: 10
          periodSeconds: 5
          timeoutSeconds: 3
          failureThreshold: 3
        securityContext:
          runAsNonRoot: true
          runAsUser: 1001
          allowPrivilegeEscalation: false
          capabilities:
            drop:
            - ALL
"""

    def _generate_k8s_service(self, service: Dict[str, Any], namespace: str) -> str:
        """Generate Kubernetes Service."""
        service_type = 'LoadBalancer' if service['type'] == 'frontend' else 'ClusterIP'

        return f"""apiVersion: v1
kind: Service
metadata:
  name: {service['name']}
  namespace: {namespace}
  labels:
    app: {service['name']}
spec:
  type: {service_type}
  ports:
  - port: 80
    targetPort: {service['port']}
    protocol: TCP
    name: http
  selector:
    app: {service['name']}
"""

    def _generate_k8s_hpa(self, service: Dict[str, Any], namespace: str) -> str:
        """Generate Horizontal Pod Autoscaler."""
        return f"""apiVersion: autoscaling/v2
kind: HorizontalPodAutoscaler
metadata:
  name: {service['name']}-hpa
  namespace: {namespace}
spec:
  scaleTargetRef:
    apiVersion: apps/v1
    kind: Deployment
    name: {service['name']}
  minReplicas: 2
  maxReplicas: 10
  metrics:
  - type: Resource
    resource:
      name: cpu
      target:
        type: Utilization
        averageUtilization: 70
  - type: Resource
    resource:
      name: memory
      target:
        type: Utilization
        averageUtilization: 80
  behavior:
    scaleDown:
      stabilizationWindowSeconds: 300
      policies:
      - type: Percent
        value: 50
        periodSeconds: 60
    scaleUp:
      stabilizationWindowSeconds: 0
      policies:
      - type: Percent
        value: 100
        periodSeconds: 15
      - type: Pods
        value: 2
        periodSeconds: 15
      selectPolicy: Max
"""

    def _generate_k8s_ingress(self, services: List[Dict[str, Any]], namespace: str) -> str:
        """Generate Kubernetes Ingress."""
        rules = ""

        for service in services:
            if service['type'] == 'frontend':
                rules += f"""  - host: {service['name']}.example.com
    http:
      paths:
      - path: /
        pathType: Prefix
        backend:
          service:
            name: {service['name']}
            port:
              number: 80
"""
            elif service['type'] == 'backend':
                rules += f"""  - host: api.example.com
    http:
      paths:
      - path: /{service['name']}
        pathType: Prefix
        backend:
          service:
            name: {service['name']}
            port:
              number: 80
"""

        return f"""apiVersion: networking.k8s.io/v1
kind: Ingress
metadata:
  name: app-ingress
  namespace: {namespace}
  annotations:
    nginx.ingress.kubernetes.io/ssl-redirect: "true"
    nginx.ingress.kubernetes.io/force-ssl-redirect: "true"
    cert-manager.io/cluster-issuer: "letsencrypt-prod"
spec:
  ingressClassName: nginx
  tls:
  - hosts:
    - example.com
    - "*.example.com"
    secretName: app-tls
  rules:
{rules}"""

    def _generate_k8s_configmap(self, namespace: str) -> str:
        """Generate Kubernetes ConfigMap."""
        return f"""apiVersion: v1
kind: ConfigMap
metadata:
  name: app-config
  namespace: {namespace}
data:
  NODE_ENV: "production"
  LOG_LEVEL: "info"
"""

    def save_infrastructure(self, output_dir: str, files: Dict[str, str]) -> None:
        """Save generated infrastructure files."""
        output_path = Path(output_dir)

        for file_path, content in files.items():
            full_path = output_path / file_path
            full_path.parent.mkdir(parents=True, exist_ok=True)

            with open(full_path, 'w') as f:
                f.write(content)

            if self.verbose:
                print(f"Created: {full_path}")


def main():
    parser = argparse.ArgumentParser(
        description='Generate Infrastructure as Code for cloud-native applications'
    )
    parser.add_argument(
        'project_path',
        help='Path to the project directory'
    )
    parser.add_argument(
        '--type',
        choices=['docker', 'kubernetes', 'terraform', 'all'],
        default='docker',
        help='Type of infrastructure to generate'
    )
    parser.add_argument(
        '--services',
        nargs='+',
        help='Specific services to generate infrastructure for'
    )
    parser.add_argument(
        '--replicas',
        type=int,
        default=3,
        help='Number of replicas for Kubernetes deployments'
    )
    parser.add_argument(
        '--namespace',
        default='default',
        help='Kubernetes namespace'
    )
    parser.add_argument(
        '--enable-hpa',
        action='store_true',
        help='Enable Horizontal Pod Autoscaling'
    )
    parser.add_argument(
        '--no-ingress',
        action='store_true',
        help='Disable Ingress generation'
    )
    parser.add_argument(
        '--context-file',
        help='Path to context JSON file from orchestrator'
    )
    parser.add_argument(
        '--fetch-latest',
        action='store_true',
        help='Fetch latest versions from Context7'
    )
    parser.add_argument(
        '--output',
        default='./infrastructure',
        help='Output directory for generated files'
    )
    parser.add_argument(
        '--verbose',
        action='store_true',
        help='Enable verbose output'
    )

    args = parser.parse_args()

    generator = InfrastructureGenerator(
        args.project_path,
        context_file=args.context_file,
        fetch_latest=args.fetch_latest,
        verbose=args.verbose
    )

    generated_files = {}

    if args.type in ['docker', 'all']:
        if args.verbose:
            print("Generating Docker infrastructure...")
        docker_files = generator.generate_docker(services=args.services)
        generated_files.update({f"docker/{k}": v for k, v in docker_files.items()})

    if args.type in ['kubernetes', 'all']:
        if args.verbose:
            print("Generating Kubernetes manifests...")
        k8s_files = generator.generate_kubernetes(
            services=args.services,
            replicas=args.replicas,
            namespace=args.namespace,
            enable_hpa=args.enable_hpa,
            enable_ingress=not args.no_ingress
        )
        generated_files.update({f"kubernetes/{k}": v for k, v in k8s_files.items()})

    generator.save_infrastructure(args.output, generated_files)

    print("\n" + "=" * 64)
    print("INFRASTRUCTURE GENERATED")
    print("=" * 64)
    print(f"📁 Output directory: {args.output}")
    print(f"📝 Files created: {len(generated_files)}")
    print(f"⚙️  Type: {args.type}")
    print("=" * 64)


if __name__ == '__main__':
    main()
