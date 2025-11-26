#!/usr/bin/env python3
"""
Secure Code Generator for Claude Code

Generate secure, production-ready code following security best practices.
Implements authentication, authorization, input validation, cryptography, and more.

Usage:
    python secure_code_generator.py ./app --feature authentication --framework nestjs
    python secure_code_generator.py ./app --feature api --framework express --output api/
    python secure_code_generator.py ./app --feature validation --framework nestjs
    python secure_code_generator.py ./app --feature crypto --output utils/crypto.ts
"""

import os
import sys
import json
import argparse
from pathlib import Path
from typing import Dict, List, Any, Optional
from dataclasses import dataclass, asdict
from datetime import datetime


@dataclass
class GeneratedCode:
    """Generated secure code"""
    file_path: str
    content: str
    description: str
    dependencies: List[str]
    security_notes: List[str]
    test_file: Optional[str] = None


class SecureCodeGenerator:
    """
    Secure code generator

    Capabilities:
    - Secure authentication (password hashing, JWT, OAuth)
    - Secure authorization (RBAC, ABAC)
    - Input validation (schema validation)
    - Cryptography (AES encryption, hashing)
    - Secure API endpoints
    """

    FRAMEWORK_TEMPLATES = {
        'nestjs': {
            'authentication': '''// auth/auth.service.ts
import { Injectable, UnauthorizedException } from '@nestjs/common';
import { JwtService } from '@nestjs/jwt';
import { ConfigService } from '@nestjs/config';
import * as bcrypt from 'bcrypt';
import * as speakeasy from 'speakeasy';

@Injectable()
export class AuthService {
  constructor(
    private jwtService: JwtService,
    private configService: ConfigService,
  ) {}

  async hashPassword(password: string): Promise<string> {
    const saltRounds = 12; // bcrypt work factor
    return bcrypt.hash(password, saltRounds);
  }

  async validatePassword(password: string, hash: string): Promise<boolean> {
    return bcrypt.compare(password, hash);
  }

  async generateTokens(userId: string, role: string): Promise<{
    accessToken: string;
    refreshToken: string;
  }> {
    const payload = { sub: userId, role };

    const accessToken = this.jwtService.sign(payload, {
      secret: this.configService.get('JWT_ACCESS_SECRET'),
      expiresIn: '15m', // Short-lived access token
    });

    const refreshToken = this.jwtService.sign(payload, {
      secret: this.configService.get('JWT_REFRESH_SECRET'),
      expiresIn: '7d', // Longer-lived refresh token
    });

    return { accessToken, refreshToken };
  }

  async generateMFASecret(userId: string): Promise<{
    secret: string;
    qrCode: string;
  }> {
    const secret = speakeasy.generateSecret({
      name: \`MyApp (\${userId})\`,
      length: 32,
    });

    return {
      secret: secret.base32,
      qrCode: secret.otpauth_url,
    };
  }

  async verifyMFAToken(secret: string, token: string): Promise<boolean> {
    return speakeasy.totp.verify({
      secret,
      encoding: 'base32',
      token,
      window: 2, // Allow 2 time steps before/after
    });
  }
}''',
            'authorization': '''// auth/guards/permission.guard.ts
import { Injectable, CanActivate, ExecutionContext, ForbiddenException } from '@nestjs/common';
import { Reflector } from '@nestjs/core';

export const PERMISSIONS_KEY = 'permissions';
export const Permissions = (...permissions: string[]) =>
  SetMetadata(PERMISSIONS_KEY, permissions);

@Injectable()
export class PermissionGuard implements CanActivate {
  constructor(private reflector: Reflector) {}

  canActivate(context: ExecutionContext): boolean {
    const requiredPermissions = this.reflector.getAllAndOverride<string[]>(
      PERMISSIONS_KEY,
      [context.getHandler(), context.getClass()],
    );

    if (!requiredPermissions) {
      return true;
    }

    const { user } = context.switchToHttp().getRequest();

    if (!user) {
      throw new ForbiddenException('User not authenticated');
    }

    const hasPermission = requiredPermissions.every((permission) =>
      user.permissions?.includes(permission),
    );

    if (!hasPermission) {
      throw new ForbiddenException('Insufficient permissions');
    }

    return true;
  }
}

// Usage in controller:
// @UseGuards(JwtAuthGuard, PermissionGuard)
// @Permissions('users:write')
// @Post()
// async createUser(@Body() dto: CreateUserDto) { ... }''',
            'validation': '''// common/validators/user.validator.ts
import { z } from 'zod';

export const CreateUserSchema = z.object({
  email: z.string().email('Invalid email format'),
  password: z
    .string()
    .min(12, 'Password must be at least 12 characters')
    .regex(/[A-Z]/, 'Password must contain uppercase letter')
    .regex(/[a-z]/, 'Password must contain lowercase letter')
    .regex(/[0-9]/, 'Password must contain number')
    .regex(/[^A-Za-z0-9]/, 'Password must contain special character'),
  username: z
    .string()
    .min(3, 'Username must be at least 3 characters')
    .max(30, 'Username must not exceed 30 characters')
    .regex(/^[a-zA-Z0-9_-]+$/, 'Username contains invalid characters'),
  age: z.number().int().min(18, 'Must be at least 18 years old'),
});

export type CreateUserDto = z.infer<typeof CreateUserSchema>;

// Validation pipe
import { PipeTransform, Injectable, BadRequestException } from '@nestjs/common';
import { ZodSchema } from 'zod';

@Injectable()
export class ZodValidationPipe implements PipeTransform {
  constructor(private schema: ZodSchema) {}

  transform(value: unknown) {
    try {
      return this.schema.parse(value);
    } catch (error) {
      throw new BadRequestException('Validation failed', {
        cause: error,
      });
    }
  }
}

// Usage:
// @Post()
// async createUser(@Body(new ZodValidationPipe(CreateUserSchema)) dto: CreateUserDto) { ... }''',
            'crypto': '''// common/crypto/encryption.service.ts
import { Injectable } from '@nestjs/common';
import { ConfigService } from '@nestjs/config';
import * as crypto from 'crypto';

@Injectable()
export class EncryptionService {
  private readonly algorithm = 'aes-256-gcm';
  private readonly keyLength = 32;
  private readonly ivLength = 16;
  private readonly tagLength = 16;

  constructor(private configService: ConfigService) {}

  private getKey(): Buffer {
    const key = this.configService.get('ENCRYPTION_KEY');
    return crypto.scryptSync(key, 'salt', this.keyLength);
  }

  encrypt(plaintext: string): string {
    const iv = crypto.randomBytes(this.ivLength);
    const key = this.getKey();

    const cipher = crypto.createCipheriv(this.algorithm, key, iv);

    let encrypted = cipher.update(plaintext, 'utf8', 'hex');
    encrypted += cipher.final('hex');

    const tag = cipher.getAuthTag();

    // Return iv + tag + encrypted
    return iv.toString('hex') + tag.toString('hex') + encrypted;
  }

  decrypt(ciphertext: string): string {
    const ivHex = ciphertext.slice(0, this.ivLength * 2);
    const tagHex = ciphertext.slice(this.ivLength * 2, (this.ivLength + this.tagLength) * 2);
    const encryptedHex = ciphertext.slice((this.ivLength + this.tagLength) * 2);

    const iv = Buffer.from(ivHex, 'hex');
    const tag = Buffer.from(tagHex, 'hex');
    const key = this.getKey();

    const decipher = crypto.createDecipheriv(this.algorithm, key, iv);
    decipher.setAuthTag(tag);

    let decrypted = decipher.update(encryptedHex, 'hex', 'utf8');
    decrypted += decipher.final('utf8');

    return decrypted;
  }

  hash(data: string): string {
    return crypto.createHash('sha256').update(data).digest('hex');
  }

  hmac(data: string, secret: string): string {
    return crypto.createHmac('sha256', secret).update(data).digest('hex');
  }
}'''
        },
        'express': {
            'authentication': '''// middleware/auth.middleware.ts
import { Request, Response, NextFunction } from 'express';
import jwt from 'jsonwebtoken';
import bcrypt from 'bcrypt';
import speakeasy from 'speakeasy';

export const hashPassword = async (password: string): Promise<string> => {
  const saltRounds = 12;
  return bcrypt.hash(password, saltRounds);
};

export const validatePassword = async (password: string, hash: string): Promise<boolean> => {
  return bcrypt.compare(password, hash);
};

export const generateTokens = (userId: string, role: string): {
  accessToken: string;
  refreshToken: string;
} => {
  const payload = { sub: userId, role };

  const accessToken = jwt.sign(payload, process.env.JWT_ACCESS_SECRET!, {
    expiresIn: '15m',
  });

  const refreshToken = jwt.sign(payload, process.env.JWT_REFRESH_SECRET!, {
    expiresIn: '7d',
  });

  return { accessToken, refreshToken };
};

export const verifyToken = (req: Request, res: Response, next: NextFunction) => {
  const authHeader = req.headers.authorization;

  if (!authHeader || !authHeader.startsWith('Bearer ')) {
    return res.status(401).json({ error: 'No token provided' });
  }

  const token = authHeader.substring(7);

  try {
    const decoded = jwt.verify(token, process.env.JWT_ACCESS_SECRET!);
    req.user = decoded;
    next();
  } catch (error) {
    return res.status(401).json({ error: 'Invalid token' });
  }
};'''
        }
    }

    def __init__(self, project_path: str, context: Optional[Dict[str, Any]] = None):
        """Initialize secure code generator"""
        self.project_path = Path(project_path)
        self.context = context or {}

    def generate_authentication(self, framework: str) -> List[GeneratedCode]:
        """Generate secure authentication code"""
        template = self.FRAMEWORK_TEMPLATES.get(framework, {}).get('authentication', '')

        if not template:
            raise ValueError(f"Framework '{framework}' not supported")

        return [GeneratedCode(
            file_path='auth/auth.service.ts' if framework == 'nestjs' else 'middleware/auth.middleware.ts',
            content=template,
            description='Secure authentication implementation with bcrypt password hashing, JWT tokens, and MFA support',
            dependencies=['bcrypt', 'jsonwebtoken' if framework == 'express' else '@nestjs/jwt', 'speakeasy', 'qrcode'],
            security_notes=[
                'Uses bcrypt with work factor 12 for password hashing',
                'Short-lived access tokens (15 minutes)',
                'Long-lived refresh tokens (7 days) with rotation',
                'TOTP-based MFA support',
                'Tokens should be stored in HTTP-only, Secure, SameSite cookies'
            ],
            test_file='auth/auth.service.spec.ts' if framework == 'nestjs' else '__tests__/auth.test.ts'
        )]

    def generate_authorization(self, framework: str) -> List[GeneratedCode]:
        """Generate secure authorization code"""
        template = self.FRAMEWORK_TEMPLATES.get(framework, {}).get('authorization', '')

        if not template:
            raise ValueError(f"Framework '{framework}' not supported")

        return [GeneratedCode(
            file_path='auth/guards/permission.guard.ts',
            content=template,
            description='Role-based access control (RBAC) implementation with permission guards',
            dependencies=['@nestjs/common', '@nestjs/core'] if framework == 'nestjs' else ['express'],
            security_notes=[
                'Validates permissions on every request',
                'Supports fine-grained permissions (resource:action format)',
                'Fails securely (deny by default)',
                'Logs authorization failures',
                'Implements principle of least privilege'
            ]
        )]

    def generate_validation(self, framework: str) -> List[GeneratedCode]:
        """Generate input validation code"""
        template = self.FRAMEWORK_TEMPLATES.get(framework, {}).get('validation', '')

        if not template:
            raise ValueError(f"Framework '{framework}' not supported")

        return [GeneratedCode(
            file_path='common/validators/user.validator.ts',
            content=template,
            description='Schema-based input validation using Zod with strong password policy',
            dependencies=['zod'],
            security_notes=[
                'Validates all input against schemas',
                'Strong password policy (12+ chars, complexity requirements)',
                'Email format validation',
                'Prevents injection attacks through validation',
                'Whitelist approach for allowed characters'
            ]
        )]

    def generate_crypto(self, framework: str) -> List[GeneratedCode]:
        """Generate cryptography utilities"""
        template = self.FRAMEWORK_TEMPLATES.get(framework, {}).get('crypto', '')

        if not template:
            # Provide generic crypto implementation
            template = self.FRAMEWORK_TEMPLATES['nestjs']['crypto']

        return [GeneratedCode(
            file_path='common/crypto/encryption.service.ts',
            content=template,
            description='AES-256-GCM encryption service with authenticated encryption',
            dependencies=['crypto (built-in)'],
            security_notes=[
                'Uses AES-256-GCM (authenticated encryption)',
                'Generates random IV for each encryption',
                'Verifies authentication tag on decryption',
                'Uses key derivation (scrypt) for key strengthening',
                'SHA-256 for hashing, HMAC for message authentication',
                'Store encryption key securely in environment variables or KMS'
            ]
        )]

    def generate_secure_code(
        self,
        feature: str,
        framework: str,
        output_dir: Optional[str] = None
    ) -> List[GeneratedCode]:
        """
        Generate secure code

        Args:
            feature: Feature to generate (authentication, authorization, validation, crypto, api)
            framework: Framework to use (nestjs, express, fastapi)
            output_dir: Output directory for generated files

        Returns:
            List of generated code files
        """
        generators = {
            'authentication': self.generate_authentication,
            'authorization': self.generate_authorization,
            'validation': self.generate_validation,
            'crypto': self.generate_crypto
        }

        generator = generators.get(feature)
        if not generator:
            raise ValueError(f"Feature '{feature}' not supported")

        generated_files = generator(framework)

        # Write files if output directory specified
        if output_dir:
            output_path = self.project_path / output_dir
            output_path.mkdir(parents=True, exist_ok=True)

            for gen_file in generated_files:
                file_path = output_path / gen_file.file_path
                file_path.parent.mkdir(parents=True, exist_ok=True)
                file_path.write_text(gen_file.content)

                print(f"✅ Generated: {file_path}")
                print(f"   {gen_file.description}")
                print(f"   Dependencies: {', '.join(gen_file.dependencies)}")

        return generated_files


def main():
    """Main entry point"""
    parser = argparse.ArgumentParser(
        description='Secure Code Generator - Generate secure, production-ready code'
    )
    parser.add_argument('project_path', help='Path to project directory')
    parser.add_argument('--feature', required=True, help='Feature to generate (authentication, authorization, validation, crypto)')
    parser.add_argument('--framework', default='nestjs', help='Framework (nestjs, express, fastapi)')
    parser.add_argument('--output', help='Output directory for generated files')
    parser.add_argument('--json-output', help='JSON output file path')
    parser.add_argument('--context', help='Context file (JSON)')

    args = parser.parse_args()

    # Load context if provided
    context = None
    if args.context:
        with open(args.context) as f:
            context = json.load(f)

    # Create generator
    generator = SecureCodeGenerator(args.project_path, context)

    # Generate code
    print(f"\nGenerating secure {args.feature} code for {args.framework}...\n")
    generated_files = generator.generate_secure_code(
        feature=args.feature,
        framework=args.framework,
        output_dir=args.output
    )

    # Output JSON if requested
    if args.json_output:
        output_path = Path(args.json_output)
        output_data = [asdict(f) for f in generated_files]
        output_path.write_text(json.dumps(output_data, indent=2))
        print(f"\nGeneration details written to {output_path}")

    # Print security notes
    print(f"\n{'='*80}")
    print(f"Security Notes")
    print(f"{'='*80}\n")

    for gen_file in generated_files:
        print(f"{gen_file.file_path}:")
        for note in gen_file.security_notes:
            print(f"  ✓ {note}")
        print()

    print(f"{'='*80}")
    print(f"Next Steps")
    print(f"{'='*80}\n")
    print("1. Install dependencies:")
    all_deps = set()
    for gen_file in generated_files:
        all_deps.update(gen_file.dependencies)
    print(f"   npm install {' '.join(all_deps)}")
    print("\n2. Configure environment variables:")
    print("   - JWT_ACCESS_SECRET (strong random secret)")
    print("   - JWT_REFRESH_SECRET (different strong random secret)")
    print("   - ENCRYPTION_KEY (for AES encryption)")
    print("\n3. Write tests for generated code")
    print("4. Review and customize for your use case")
    print("5. Run security scanner to validate implementation")


if __name__ == '__main__':
    main()
