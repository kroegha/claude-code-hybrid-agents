#!/usr/bin/env python3
"""
E2E Test Generator for Engineering Team - Senior QA
Generates Playwright E2E tests with page object models, visual regression, and accessibility testing.
"""

import os
import json
import argparse
from pathlib import Path
from typing import Dict, List, Any, Optional
from datetime import datetime


class E2ETestGenerator:
    """Generate comprehensive Playwright E2E tests with page object models."""

    FRAMEWORK_VERSIONS = {
        'playwright': '1.40.0',
        'node': '22.0.0',
        'typescript': '5.3.0',
        'axe-core': '4.8.0',
    }

    # Test patterns by feature type
    TEST_PATTERNS = {
        'crud': ['list', 'create', 'read', 'update', 'delete', 'search', 'filter', 'sort', 'pagination'],
        'form': ['validation', 'submission', 'error-handling', 'reset', 'autosave', 'file-upload'],
        'auth': ['login', 'logout', 'register', 'forgot-password', 'profile', 'permissions'],
        'navigation': ['routing', 'breadcrumbs', 'menu', 'tabs', 'deep-linking'],
        'realtime': ['websocket', 'polling', 'sse', 'notifications', 'sync'],
    }

    # Accessibility checks
    ACCESSIBILITY_CHECKS = {
        'wcag-a': ['color-contrast', 'keyboard-navigation', 'alt-text', 'form-labels'],
        'wcag-aa': ['focus-visible', 'link-purpose', 'heading-levels', 'aria-labels', 'skip-links'],
        'wcag-aaa': ['enhanced-contrast', 'text-spacing', 'animation-control', 'timeout-warnings'],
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

        # Context7 integration for latest framework versions
        if fetch_latest:
            self.versions = self._fetch_context7_versions()
        else:
            self.versions = self.FRAMEWORK_VERSIONS.copy()

        self.frontend_path = self._detect_frontend_path()
        self.backend_path = self._detect_backend_path()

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
        Fetch latest framework versions from Context7 MCP server.

        Context7 Query Example:
        - resolve-library-id: "playwright"
        - get-library-docs: "/microsoft/playwright", topic="installation"
        """
        # TODO: Implement actual Context7 MCP integration when available
        # For now, return hardcoded latest LTS versions
        return self.FRAMEWORK_VERSIONS.copy()

    def _detect_frontend_path(self) -> Optional[Path]:
        """Detect frontend application path."""
        candidates = [
            self.project_path / 'apps' / 'frontend',
            self.project_path / 'apps' / 'web',
            self.project_path / 'frontend',
            self.project_path / 'web',
            self.project_path / 'client',
        ]

        for candidate in candidates:
            if candidate.exists() and (candidate / 'package.json').exists():
                return candidate

        # Check if project root is the frontend
        if (self.project_path / 'package.json').exists():
            return self.project_path

        return None

    def _detect_backend_path(self) -> Optional[Path]:
        """Detect backend application path."""
        candidates = [
            self.project_path / 'apps' / 'backend',
            self.project_path / 'apps' / 'api',
            self.project_path / 'backend',
            self.project_path / 'api',
            self.project_path / 'server',
        ]

        for candidate in candidates:
            if candidate.exists():
                return candidate

        return None

    def analyze_features(self) -> List[Dict[str, Any]]:
        """Analyze project structure to identify features for testing."""
        features = []

        if not self.frontend_path:
            if self.verbose:
                print("Warning: No frontend path detected")
            return features

        # Analyze Next.js App Router structure
        app_dir = self.frontend_path / 'src' / 'app'
        if app_dir.exists():
            features.extend(self._analyze_app_router(app_dir))

        # Analyze Pages Router structure
        pages_dir = self.frontend_path / 'src' / 'pages'
        if pages_dir.exists():
            features.extend(self._analyze_pages_router(pages_dir))

        # Analyze features directory
        features_dir = self.frontend_path / 'src' / 'features'
        if features_dir.exists():
            features.extend(self._analyze_features_directory(features_dir))

        return features

    def _analyze_app_router(self, app_dir: Path) -> List[Dict[str, Any]]:
        """Analyze Next.js App Router structure."""
        features = []

        for route_dir in app_dir.iterdir():
            if route_dir.is_dir() and not route_dir.name.startswith('_'):
                feature = {
                    'name': route_dir.name,
                    'type': self._infer_feature_type(route_dir.name),
                    'routes': self._extract_routes(route_dir),
                    'pages': self._extract_pages(route_dir),
                }
                features.append(feature)

        return features

    def _analyze_pages_router(self, pages_dir: Path) -> List[Dict[str, Any]]:
        """Analyze Next.js Pages Router structure."""
        features = []

        for page_file in pages_dir.rglob('*.tsx'):
            if not page_file.name.startswith('_'):
                route = str(page_file.relative_to(pages_dir)).replace('.tsx', '').replace('\\', '/')
                feature_name = page_file.stem

                feature = {
                    'name': feature_name,
                    'type': self._infer_feature_type(feature_name),
                    'routes': [route],
                    'pages': [str(page_file)],
                }
                features.append(feature)

        return features

    def _analyze_features_directory(self, features_dir: Path) -> List[Dict[str, Any]]:
        """Analyze features directory structure."""
        features = []

        for feature_dir in features_dir.iterdir():
            if feature_dir.is_dir():
                feature = {
                    'name': feature_dir.name,
                    'type': self._infer_feature_type(feature_dir.name),
                    'routes': [],
                    'pages': [],
                    'components': list(feature_dir.glob('components/*.tsx')),
                }
                features.append(feature)

        return features

    def _infer_feature_type(self, name: str) -> str:
        """Infer feature type from name."""
        name_lower = name.lower()

        if any(word in name_lower for word in ['user', 'account', 'profile', 'auth', 'login']):
            return 'auth'
        elif any(word in name_lower for word in ['list', 'table', 'grid', 'manage']):
            return 'crud'
        elif any(word in name_lower for word in ['form', 'create', 'edit', 'update']):
            return 'form'
        elif any(word in name_lower for word in ['nav', 'menu', 'sidebar', 'header']):
            return 'navigation'
        elif any(word in name_lower for word in ['chat', 'notification', 'realtime', 'live']):
            return 'realtime'
        else:
            return 'crud'  # Default

    def _extract_routes(self, route_dir: Path) -> List[str]:
        """Extract routes from directory structure."""
        routes = []

        if (route_dir / 'page.tsx').exists():
            route = f"/{route_dir.name}"
            routes.append(route)

        # Check for dynamic routes
        for subdir in route_dir.iterdir():
            if subdir.is_dir() and subdir.name.startswith('[') and subdir.name.endswith(']'):
                param = subdir.name[1:-1]
                route = f"/{route_dir.name}/:{param}"
                routes.append(route)

        return routes

    def _extract_pages(self, route_dir: Path) -> List[str]:
        """Extract page files from directory."""
        pages = []

        for page_file in route_dir.rglob('page.tsx'):
            pages.append(str(page_file))

        return pages

    def generate_e2e_tests(
        self,
        feature: Optional[str] = None,
        test_types: Optional[List[str]] = None,
        browsers: Optional[List[str]] = None,
        accessibility_level: str = 'wcag-aa',
        visual_regression: bool = False,
        parallel: bool = True
    ) -> Dict[str, Any]:
        """
        Generate comprehensive E2E tests for features.

        Args:
            feature: Specific feature to test (None for all)
            test_types: Types of tests to generate
            browsers: Browsers to test on
            accessibility_level: WCAG conformance level
            visual_regression: Include visual regression tests
            parallel: Enable parallel test execution

        Returns:
            Dictionary with test files and configuration
        """
        features = self.analyze_features()

        if feature:
            features = [f for f in features if f['name'] == feature]

        if not features:
            return {
                'error': f"No features found{' for ' + feature if feature else ''}",
                'files': {}
            }

        test_types = test_types or ['functional', 'accessibility', 'visual']
        browsers = browsers or ['chromium', 'firefox', 'webkit']

        generated_files = {}

        # Generate Playwright config
        generated_files['playwright.config.ts'] = self._generate_playwright_config(
            browsers, parallel, accessibility_level
        )

        # Generate global setup
        generated_files['tests/e2e/global-setup.ts'] = self._generate_global_setup()

        # Generate global teardown
        generated_files['tests/e2e/global-teardown.ts'] = self._generate_global_teardown()

        # Generate base page object
        generated_files['tests/e2e/pages/base.page.ts'] = self._generate_base_page()

        # Generate tests for each feature
        for feat in features:
            # Generate page object model
            pom_file = f"tests/e2e/pages/{feat['name']}.page.ts"
            generated_files[pom_file] = self._generate_page_object(feat)

            # Generate functional tests
            if 'functional' in test_types:
                test_file = f"tests/e2e/specs/{feat['name']}.spec.ts"
                generated_files[test_file] = self._generate_functional_tests(feat)

            # Generate accessibility tests
            if 'accessibility' in test_types:
                a11y_file = f"tests/e2e/specs/{feat['name']}.a11y.spec.ts"
                generated_files[a11y_file] = self._generate_accessibility_tests(
                    feat, accessibility_level
                )

            # Generate visual regression tests
            if visual_regression and 'visual' in test_types:
                visual_file = f"tests/e2e/specs/{feat['name']}.visual.spec.ts"
                generated_files[visual_file] = self._generate_visual_tests(feat)

        # Generate test utilities
        generated_files['tests/e2e/utils/test-helpers.ts'] = self._generate_test_helpers()
        generated_files['tests/e2e/utils/accessibility-helpers.ts'] = self._generate_accessibility_helpers()

        # Generate fixtures
        generated_files['tests/e2e/fixtures/test-data.ts'] = self._generate_test_fixtures()

        return {
            'features_tested': len(features),
            'test_types': test_types,
            'browsers': browsers,
            'accessibility_level': accessibility_level,
            'visual_regression': visual_regression,
            'files': generated_files,
            'next_steps': [
                'npm install -D @playwright/test @axe-core/playwright',
                'npx playwright install',
                'npm run test:e2e',
            ]
        }

    def _generate_playwright_config(
        self,
        browsers: List[str],
        parallel: bool,
        accessibility_level: str
    ) -> str:
        """Generate Playwright configuration."""
        projects = []
        for browser in browsers:
            projects.append(f"""    {{
      name: '{browser}',
      use: {{ ...devices['Desktop {browser.capitalize()}'] }},
    }}""")

        return f"""import {{ defineConfig, devices }} from '@playwright/test';

/**
 * Playwright E2E Test Configuration
 * Generated by Engineering Team - Senior QA
 */
export default defineConfig({{
  testDir: './tests/e2e/specs',
  fullyParallel: {str(parallel).lower()},
  forbidOnly: !!process.env.CI,
  retries: process.env.CI ? 2 : 0,
  workers: process.env.CI ? 1 : undefined,
  reporter: [
    ['html'],
    ['json', {{ outputFile: 'test-results/results.json' }}],
    ['junit', {{ outputFile: 'test-results/junit.xml' }}],
  ],

  use: {{
    baseURL: process.env.BASE_URL || 'http://localhost:3000',
    trace: 'on-first-retry',
    screenshot: 'only-on-failure',
    video: 'retain-on-failure',
  }},

  projects: [
{chr(10).join(projects)},
  ],

  webServer: {{
    command: 'npm run dev',
    url: 'http://localhost:3000',
    reuseExistingServer: !process.env.CI,
    timeout: 120 * 1000,
  }},

  globalSetup: './tests/e2e/global-setup.ts',
  globalTeardown: './tests/e2e/global-teardown.ts',
}});
"""

    def _generate_global_setup(self) -> str:
        """Generate global setup file."""
        return """import { chromium, FullConfig } from '@playwright/test';

/**
 * Global setup for E2E tests
 * Runs once before all tests
 */
async function globalSetup(config: FullConfig) {
  console.log('🚀 Starting E2E test suite...');

  // Optional: Setup test database
  // Optional: Seed test data
  // Optional: Start services

  const { baseURL } = config.use;

  // Wait for application to be ready
  const browser = await chromium.launch();
  const page = await browser.newPage();

  try {
    await page.goto(baseURL || 'http://localhost:3000');
    await page.waitForLoadState('networkidle');
    console.log('✅ Application is ready');
  } catch (error) {
    console.error('❌ Application failed to start:', error);
    throw error;
  } finally {
    await browser.close();
  }
}

export default globalSetup;
"""

    def _generate_global_teardown(self) -> str:
        """Generate global teardown file."""
        return """import { FullConfig } from '@playwright/test';

/**
 * Global teardown for E2E tests
 * Runs once after all tests
 */
async function globalTeardown(config: FullConfig) {
  console.log('🧹 Cleaning up after E2E tests...');

  // Optional: Cleanup test database
  // Optional: Stop services
  // Optional: Generate reports

  console.log('✅ Cleanup complete');
}

export default globalTeardown;
"""

    def _generate_base_page(self) -> str:
        """Generate base page object class."""
        return """import { Page, Locator } from '@playwright/test';
import AxeBuilder from '@axe-core/playwright';

/**
 * Base Page Object Model
 * Provides common functionality for all page objects
 */
export class BasePage {
  readonly page: Page;

  constructor(page: Page) {
    this.page = page;
  }

  /**
   * Navigate to a URL
   */
  async goto(path: string = '/') {
    await this.page.goto(path);
    await this.page.waitForLoadState('networkidle');
  }

  /**
   * Wait for an element to be visible
   */
  async waitForElement(selector: string, timeout: number = 5000) {
    await this.page.waitForSelector(selector, { state: 'visible', timeout });
  }

  /**
   * Click an element with retry logic
   */
  async clickElement(selector: string) {
    await this.page.click(selector);
  }

  /**
   * Fill a form field
   */
  async fillField(selector: string, value: string) {
    await this.page.fill(selector, value);
  }

  /**
   * Get element text content
   */
  async getTextContent(selector: string): Promise<string> {
    return await this.page.textContent(selector) || '';
  }

  /**
   * Check if element exists
   */
  async elementExists(selector: string): Promise<boolean> {
    return await this.page.locator(selector).count() > 0;
  }

  /**
   * Take a screenshot
   */
  async takeScreenshot(name: string) {
    await this.page.screenshot({ path: `screenshots/${name}.png`, fullPage: true });
  }

  /**
   * Run accessibility scan
   */
  async checkAccessibility(level: 'A' | 'AA' | 'AAA' = 'AA') {
    const accessibilityScanResults = await new AxeBuilder({ page: this.page })
      .withTags([`wcag2${level.toLowerCase()}`])
      .analyze();

    return accessibilityScanResults;
  }

  /**
   * Wait for network to be idle
   */
  async waitForNetworkIdle() {
    await this.page.waitForLoadState('networkidle');
  }

  /**
   * Execute keyboard shortcut
   */
  async pressKeys(keys: string) {
    await this.page.keyboard.press(keys);
  }

  /**
   * Scroll to element
   */
  async scrollToElement(selector: string) {
    await this.page.locator(selector).scrollIntoViewIfNeeded();
  }
}
"""

    def _generate_page_object(self, feature: Dict[str, Any]) -> str:
        """Generate page object model for a feature."""
        feature_name = feature['name']
        class_name = ''.join(word.capitalize() for word in feature_name.split('-'))

        # Generate locators based on feature type
        locators = self._generate_locators_for_feature(feature)

        return f"""import {{ Page }} from '@playwright/test';
import {{ BasePage }} from './base.page';

/**
 * Page Object Model for {feature_name}
 * Generated by Engineering Team - Senior QA
 */
export class {class_name}Page extends BasePage {{
  // Locators
{locators}

  constructor(page: Page) {{
    super(page);
  }}

  /**
   * Navigate to {feature_name} page
   */
  async navigate() {{
    await this.goto('/{feature_name}');
  }}

{self._generate_page_methods(feature)}
}}
"""

    def _generate_locators_for_feature(self, feature: Dict[str, Any]) -> str:
        """Generate locators based on feature type."""
        feature_type = feature['type']
        locators = []

        if feature_type == 'crud':
            locators = [
                "readonly table = () => this.page.locator('[data-testid=\"data-table\"]');",
                "readonly createButton = () => this.page.locator('[data-testid=\"create-button\"]');",
                "readonly searchInput = () => this.page.locator('[data-testid=\"search-input\"]');",
                "readonly filterButton = () => this.page.locator('[data-testid=\"filter-button\"]');",
                "readonly row = (index: number) => this.page.locator(`[data-testid=\"table-row-${index}\"]`);",
                "readonly editButton = (id: string) => this.page.locator(`[data-testid=\"edit-${id}\"]`);",
                "readonly deleteButton = (id: string) => this.page.locator(`[data-testid=\"delete-${id}\"]`);",
            ]
        elif feature_type == 'form':
            locators = [
                "readonly form = () => this.page.locator('form');",
                "readonly submitButton = () => this.page.locator('[type=\"submit\"]');",
                "readonly cancelButton = () => this.page.locator('[data-testid=\"cancel-button\"]');",
                "readonly errorMessage = () => this.page.locator('[role=\"alert\"]');",
            ]
        elif feature_type == 'auth':
            locators = [
                "readonly emailInput = () => this.page.locator('[name=\"email\"]');",
                "readonly passwordInput = () => this.page.locator('[name=\"password\"]');",
                "readonly submitButton = () => this.page.locator('[type=\"submit\"]');",
                "readonly errorMessage = () => this.page.locator('[role=\"alert\"]');",
                "readonly logoutButton = () => this.page.locator('[data-testid=\"logout\"]');",
            ]
        else:
            locators = [
                "readonly container = () => this.page.locator('main');",
                "readonly heading = () => this.page.locator('h1');",
            ]

        return '\n  '.join(locators)

    def _generate_page_methods(self, feature: Dict[str, Any]) -> str:
        """Generate page methods based on feature type."""
        feature_type = feature['type']
        methods = []

        if feature_type == 'crud':
            methods = [
                """  /**
   * Search for items
   */
  async search(query: string) {
    await this.searchInput().fill(query);
    await this.waitForNetworkIdle();
  }""",
                """  /**
   * Click create button
   */
  async clickCreate() {
    await this.createButton().click();
  }""",
                """  /**
   * Get table rows count
   */
  async getRowsCount(): Promise<number> {
    return await this.page.locator('[data-testid^="table-row-"]').count();
  }""",
            ]
        elif feature_type == 'form':
            methods = [
                """  /**
   * Submit form
   */
  async submitForm() {
    await this.submitButton().click();
  }""",
                """  /**
   * Cancel form
   */
  async cancelForm() {
    await this.cancelButton().click();
  }""",
            ]
        elif feature_type == 'auth':
            methods = [
                """  /**
   * Login with credentials
   */
  async login(email: string, password: string) {
    await this.emailInput().fill(email);
    await this.passwordInput().fill(password);
    await this.submitButton().click();
  }""",
                """  /**
   * Logout
   */
  async logout() {
    await this.logoutButton().click();
  }""",
            ]

        return '\n\n'.join(methods)

    def _generate_functional_tests(self, feature: Dict[str, Any]) -> str:
        """Generate functional E2E tests."""
        feature_name = feature['name']
        class_name = ''.join(word.capitalize() for word in feature_name.split('-'))
        feature_type = feature['type']

        test_cases = self._generate_test_cases_for_type(feature_type, feature_name, class_name)

        return f"""import {{ test, expect }} from '@playwright/test';
import {{ {class_name}Page }} from '../pages/{feature_name}.page';

/**
 * E2E Tests for {feature_name}
 * Generated by Engineering Team - Senior QA
 */
test.describe('{feature_name} Feature', () => {{
  let page: {class_name}Page;

  test.beforeEach(async ({{ page: playwrightPage }}) => {{
    page = new {class_name}Page(playwrightPage);
    await page.navigate();
  }});

{test_cases}
}});
"""

    def _generate_test_cases_for_type(self, feature_type: str, feature_name: str, class_name: str) -> str:
        """Generate test cases based on feature type."""
        patterns = self.TEST_PATTERNS.get(feature_type, ['basic'])
        test_cases = []

        if feature_type == 'crud':
            test_cases = [
                """  test('should display list of items', async () => {
    const count = await page.getRowsCount();
    expect(count).toBeGreaterThan(0);
  });""",
                """  test('should search items', async () => {
    await page.search('test');
    const count = await page.getRowsCount();
    expect(count).toBeGreaterThanOrEqual(0);
  });""",
                """  test('should navigate to create page', async () => {
    await page.clickCreate();
    await expect(page.page).toHaveURL(/.*\\/create/);
  });""",
            ]
        elif feature_type == 'form':
            test_cases = [
                """  test('should display form', async () => {
    await expect(page.form()).toBeVisible();
  });""",
                """  test('should show validation errors', async () => {
    await page.submitForm();
    await expect(page.errorMessage()).toBeVisible();
  });""",
            ]
        elif feature_type == 'auth':
            test_cases = [
                """  test('should login with valid credentials', async () => {
    await page.login('test@example.com', 'password123');
    await expect(page.page).toHaveURL(/.*\\/dashboard/);
  });""",
                """  test('should show error for invalid credentials', async () => {
    await page.login('invalid@example.com', 'wrong');
    await expect(page.errorMessage()).toBeVisible();
  });""",
            ]
        else:
            test_cases = [
                """  test('should display page correctly', async () => {
    await expect(page.container()).toBeVisible();
  });""",
            ]

        return '\n\n'.join(test_cases)

    def _generate_accessibility_tests(self, feature: Dict[str, Any], level: str) -> str:
        """Generate accessibility tests."""
        feature_name = feature['name']
        class_name = ''.join(word.capitalize() for word in feature_name.split('-'))

        checks = self.ACCESSIBILITY_CHECKS.get(level, self.ACCESSIBILITY_CHECKS['wcag-aa'])

        return f"""import {{ test, expect }} from '@playwright/test';
import {{ {class_name}Page }} from '../pages/{feature_name}.page';
import AxeBuilder from '@axe-core/playwright';

/**
 * Accessibility Tests for {feature_name}
 * Testing {level.upper()} compliance
 * Generated by Engineering Team - Senior QA
 */
test.describe('{feature_name} Accessibility', () => {{
  let page: {class_name}Page;

  test.beforeEach(async ({{ page: playwrightPage }}) => {{
    page = new {class_name}Page(playwrightPage);
    await page.navigate();
  }});

  test('should not have accessibility violations', async () => {{
    const accessibilityScanResults = await new AxeBuilder({{ page: page.page }})
      .withTags(['wcag2{level.split('-')[1].lower()}'])
      .analyze();

    expect(accessibilityScanResults.violations).toEqual([]);
  }});

  test('should be keyboard navigable', async () => {{
    // Tab through interactive elements
    await page.page.keyboard.press('Tab');
    const focusedElement = await page.page.evaluate(() => document.activeElement?.tagName);
    expect(focusedElement).toBeTruthy();
  }});

  test('should have proper ARIA labels', async () => {{
    const elementsWithAriaLabel = await page.page.locator('[aria-label]').count();
    expect(elementsWithAriaLabel).toBeGreaterThan(0);
  }});

  test('should have sufficient color contrast', async () => {{
    const accessibilityScanResults = await new AxeBuilder({{ page: page.page }})
      .withTags(['cat.color'])
      .analyze();

    expect(accessibilityScanResults.violations).toEqual([]);
  }});

  test('should have proper heading hierarchy', async () => {{
    const h1Count = await page.page.locator('h1').count();
    expect(h1Count).toBe(1);
  }});

  test('should support screen readers', async () => {{
    const landmarkCount = await page.page.locator('[role="main"], [role="navigation"], [role="banner"]').count();
    expect(landmarkCount).toBeGreaterThan(0);
  }});
}});
"""

    def _generate_visual_tests(self, feature: Dict[str, Any]) -> str:
        """Generate visual regression tests."""
        feature_name = feature['name']
        class_name = ''.join(word.capitalize() for word in feature_name.split('-'))

        return f"""import {{ test, expect }} from '@playwright/test';
import {{ {class_name}Page }} from '../pages/{feature_name}.page';

/**
 * Visual Regression Tests for {feature_name}
 * Generated by Engineering Team - Senior QA
 */
test.describe('{feature_name} Visual Regression', () => {{
  let page: {class_name}Page;

  test.beforeEach(async ({{ page: playwrightPage }}) => {{
    page = new {class_name}Page(playwrightPage);
    await page.navigate();
  }});

  test('should match desktop screenshot', async () => {{
    await expect(page.page).toHaveScreenshot('{feature_name}-desktop.png', {{
      fullPage: true,
    }});
  }});

  test('should match mobile screenshot', async ({{ page: playwrightPage }}) => {{
    await playwrightPage.setViewportSize({{ width: 375, height: 667 }});
    page = new {class_name}Page(playwrightPage);
    await page.navigate();

    await expect(page.page).toHaveScreenshot('{feature_name}-mobile.png', {{
      fullPage: true,
    }});
  }});

  test('should match tablet screenshot', async ({{ page: playwrightPage }}) => {{
    await playwrightPage.setViewportSize({{ width: 768, height: 1024 }});
    page = new {class_name}Page(playwrightPage);
    await page.navigate();

    await expect(page.page).toHaveScreenshot('{feature_name}-tablet.png', {{
      fullPage: true,
    }});
  }});
}});
"""

    def _generate_test_helpers(self) -> str:
        """Generate test helper utilities."""
        return """/**
 * Test Helper Utilities
 * Common utilities for E2E tests
 */

export async function waitForAnimation(page: any, selector: string) {
  await page.waitForSelector(selector);
  await page.evaluate((sel: string) => {
    const element = document.querySelector(sel);
    if (element) {
      return Promise.all(element.getAnimations().map(animation => animation.finished));
    }
  }, selector);
}

export async function mockAPIResponse(page: any, url: string, response: any) {
  await page.route(url, route => route.fulfill({
    status: 200,
    contentType: 'application/json',
    body: JSON.stringify(response),
  }));
}

export async function waitForNetworkIdle(page: any, timeout: number = 5000) {
  await page.waitForLoadState('networkidle', { timeout });
}

export function generateTestId(prefix: string, suffix?: string): string {
  return suffix ? `${prefix}-${suffix}` : prefix;
}
"""

    def _generate_accessibility_helpers(self) -> str:
        """Generate accessibility helper utilities."""
        return """import { Page } from '@playwright/test';
import AxeBuilder from '@axe-core/playwright';

/**
 * Accessibility Helper Utilities
 */

export async function runAccessibilityScan(page: Page, level: 'A' | 'AA' | 'AAA' = 'AA') {
  return await new AxeBuilder({ page })
    .withTags([`wcag2${level.toLowerCase()}`])
    .analyze();
}

export async function checkKeyboardNavigation(page: Page) {
  const interactiveElements = await page.locator('button, a, input, select, textarea').all();

  for (const element of interactiveElements) {
    await element.focus();
    const isFocused = await element.evaluate(el => el === document.activeElement);
    if (!isFocused) {
      return false;
    }
  }

  return true;
}

export async function checkColorContrast(page: Page) {
  const results = await new AxeBuilder({ page })
    .withTags(['cat.color'])
    .analyze();

  return results.violations.length === 0;
}

export async function checkAriaLabels(page: Page) {
  const elementsWithoutLabels = await page.locator('button:not([aria-label]), a:not([aria-label])').count();
  return elementsWithoutLabels === 0;
}
"""

    def _generate_test_fixtures(self) -> str:
        """Generate test data fixtures."""
        return """/**
 * Test Data Fixtures
 * Reusable test data for E2E tests
 */

export const testUsers = {
  valid: {
    email: 'test@example.com',
    password: 'Test123!@#',
  },
  invalid: {
    email: 'invalid@example.com',
    password: 'wrong',
  },
  admin: {
    email: 'admin@example.com',
    password: 'Admin123!@#',
  },
};

export const testData = {
  users: [
    { id: '1', name: 'John Doe', email: 'john@example.com' },
    { id: '2', name: 'Jane Smith', email: 'jane@example.com' },
  ],
  products: [
    { id: '1', name: 'Product 1', price: 99.99 },
    { id: '2', name: 'Product 2', price: 149.99 },
  ],
};

export function generateRandomEmail(): string {
  return `test-${Date.now()}@example.com`;
}

export function generateRandomString(length: number = 10): string {
  return Math.random().toString(36).substring(2, length + 2);
}
"""

    def save_tests(self, output_dir: str, tests: Dict[str, Any]) -> None:
        """Save generated tests to files."""
        output_path = Path(output_dir)

        for file_path, content in tests.get('files', {}).items():
            full_path = output_path / file_path
            full_path.parent.mkdir(parents=True, exist_ok=True)

            with open(full_path, 'w') as f:
                f.write(content)

            if self.verbose:
                print(f"Created: {full_path}")


def main():
    parser = argparse.ArgumentParser(
        description='Generate Playwright E2E tests with page object models'
    )
    parser.add_argument(
        'project_path',
        help='Path to the project directory'
    )
    parser.add_argument(
        '--feature',
        help='Generate tests for specific feature'
    )
    parser.add_argument(
        '--test-types',
        nargs='+',
        choices=['functional', 'accessibility', 'visual'],
        default=['functional', 'accessibility'],
        help='Types of tests to generate'
    )
    parser.add_argument(
        '--browsers',
        nargs='+',
        choices=['chromium', 'firefox', 'webkit'],
        default=['chromium'],
        help='Browsers to test on'
    )
    parser.add_argument(
        '--accessibility-level',
        choices=['wcag-a', 'wcag-aa', 'wcag-aaa'],
        default='wcag-aa',
        help='WCAG conformance level'
    )
    parser.add_argument(
        '--visual-regression',
        action='store_true',
        help='Include visual regression tests'
    )
    parser.add_argument(
        '--no-parallel',
        action='store_true',
        help='Disable parallel test execution'
    )
    parser.add_argument(
        '--context-file',
        help='Path to context JSON file from orchestrator'
    )
    parser.add_argument(
        '--fetch-latest',
        action='store_true',
        help='Fetch latest framework versions from Context7'
    )
    parser.add_argument(
        '--output',
        help='Output directory for generated tests'
    )
    parser.add_argument(
        '--json',
        action='store_true',
        help='Output results as JSON'
    )
    parser.add_argument(
        '--verbose',
        action='store_true',
        help='Enable verbose output'
    )

    args = parser.parse_args()

    generator = E2ETestGenerator(
        args.project_path,
        context_file=args.context_file,
        fetch_latest=args.fetch_latest,
        verbose=args.verbose
    )

    result = generator.generate_e2e_tests(
        feature=args.feature,
        test_types=args.test_types,
        browsers=args.browsers,
        accessibility_level=args.accessibility_level,
        visual_regression=args.visual_regression,
        parallel=not args.no_parallel
    )

    if args.output:
        generator.save_tests(args.output, result)

    if args.json:
        print(json.dumps(result, indent=2))
    else:
        print("\n" + "=" * 64)
        print("E2E TESTS GENERATED")
        print("=" * 64)
        print(f"Features tested: {result.get('features_tested', 0)}")
        print(f"Test types: {', '.join(result.get('test_types', []))}")
        print(f"Browsers: {', '.join(result.get('browsers', []))}")
        print(f"Accessibility: {result.get('accessibility_level', 'N/A')}")
        print(f"Visual regression: {result.get('visual_regression', False)}")
        print(f"\n📝 Files created: {len(result.get('files', {}))}")
        print("\n📝 Next steps:")
        for step in result.get('next_steps', []):
            print(f"   {step}")
        print("=" * 64)


if __name__ == '__main__':
    main()
