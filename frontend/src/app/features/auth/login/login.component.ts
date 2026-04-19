import { CommonModule } from '@angular/common';
import { Component, inject, signal } from '@angular/core';
import { FormBuilder, ReactiveFormsModule, Validators } from '@angular/forms';
import { Router } from '@angular/router';

import { AuthService } from '../../../core/services/auth.service';

@Component({
  selector: 'app-login',
  standalone: true,
  imports: [CommonModule, ReactiveFormsModule],
  templateUrl: './login.component.html',
  styleUrls: ['./login.component.scss'],
})
export class LoginComponent {
  private fb = inject(FormBuilder);
  private auth = inject(AuthService);
  private router = inject(Router);

  loading = signal(false);
  errorMsg = signal<string | null>(null);

  form = this.fb.nonNullable.group({
    username: ['admin', [Validators.required, Validators.minLength(3)]],
    password: ['Admin123!', [Validators.required, Validators.minLength(6)]],
  });

  submit(): void {
    if (this.form.invalid) {
      this.form.markAllAsTouched();
      return;
    }
    this.loading.set(true);
    this.errorMsg.set(null);
    this.auth.login(this.form.getRawValue()).subscribe({
      next: () => {
        this.loading.set(false);
        this.router.navigate(['/dashboard']);
      },
      error: (err) => {
        this.loading.set(false);
        // Si el backend no está disponible (status 0 = no se pudo conectar),
        // entramos en modo demo como Administrador para no bloquear el acceso.
        if (err?.status === 0) {
          this.auth.enterDemoMode('Administrador');
          this.router.navigate(['/dashboard']);
          return;
        }
        this.errorMsg.set(err?.error?.detail ?? 'No se pudo iniciar sesión');
      },
    });
  }

  entrarDemo(rol: 'Administrador' | 'Cliente' | 'Taller' | 'Tecnico'): void {
    this.auth.enterDemoMode(rol);
    this.router.navigate(['/dashboard']);
  }
}
