import { CommonModule } from '@angular/common';
import { Component, inject, signal } from '@angular/core';
import { FormBuilder, ReactiveFormsModule, Validators } from '@angular/forms';

import { ApiService } from '../../core/services/api.service';
import { AuthService } from '../../core/services/auth.service';

interface Perfil {
  id: number;
  username: string;
  email: string;
  nombres: string;
  apellidos: string;
  telefono?: string | null;
  documento?: string | null;
  direccion?: string | null;
  rol?: string | null;
  permisos: string[];
}

@Component({
  selector: 'app-perfil',
  standalone: true,
  imports: [CommonModule, ReactiveFormsModule],
  template: `
    <h1 class="page-title">Mi perfil</h1>
    <p class="page-subtitle">Información personal y configuración de cuenta.</p>

    <div *ngIf="msgOk()" class="alert alert-success">{{ msgOk() }}</div>
    <div *ngIf="msgErr()" class="alert alert-error">{{ msgErr() }}</div>

    <div class="grid two">
      <div class="card">
        <h3>Datos personales</h3>
        <form [formGroup]="form" (ngSubmit)="guardar()">
          <div class="form-group">
            <label>Nombres</label>
            <input formControlName="nombres" />
          </div>
          <div class="form-group">
            <label>Apellidos</label>
            <input formControlName="apellidos" />
          </div>
          <div class="form-group">
            <label>Teléfono</label>
            <input formControlName="telefono" />
          </div>
          <div class="form-group">
            <label>Dirección</label>
            <input formControlName="direccion" />
          </div>
          <button class="btn btn-primary" type="submit">Guardar cambios</button>
        </form>
      </div>

      <div class="card">
        <h3>Cambiar contraseña</h3>
        <form [formGroup]="passForm" (ngSubmit)="cambiarPassword()">
          <div class="form-group">
            <label>Contraseña actual</label>
            <input type="password" formControlName="password_actual" />
          </div>
          <div class="form-group">
            <label>Nueva contraseña</label>
            <input type="password" formControlName="nueva_password" />
            <small style="color: var(--color-text-muted)">Mínimo 8 caracteres</small>
          </div>
          <button class="btn btn-outline" type="submit" [disabled]="passForm.invalid">Actualizar</button>
        </form>
      </div>
    </div>

    <div class="card" style="margin-top: 18px" *ngIf="perfil() as p">
      <h3>Cuenta</h3>
      <div class="kv"><span>Usuario</span><strong>{{ p.username }}</strong></div>
      <div class="kv"><span>Email</span><strong>{{ p.email }}</strong></div>
      <div class="kv"><span>Rol</span><strong>{{ p.rol || '—' }}</strong></div>
      <div class="kv"><span>Permisos</span>
        <span><span class="badge badge-info" *ngFor="let p of p.permisos" style="margin-right:4px">{{ p }}</span></span>
      </div>
    </div>
  `,
  styles: [
    `
      .grid.two { grid-template-columns: 1fr 1fr; gap: 18px; }
      .kv { display: flex; justify-content: space-between; padding: 8px 0; border-bottom: 1px dashed var(--color-border); }
      .kv:last-child { border-bottom: none; }
      @media (max-width: 800px) { .grid.two { grid-template-columns: 1fr; } }
    `,
  ],
})
export class PerfilComponent {
  private api = inject(ApiService);
  private fb = inject(FormBuilder);
  private auth = inject(AuthService);

  perfil = signal<Perfil | null>(null);
  msgOk = signal<string | null>(null);
  msgErr = signal<string | null>(null);

  form = this.fb.nonNullable.group({
    nombres: ['', Validators.required],
    apellidos: ['', Validators.required],
    telefono: [''],
    direccion: [''],
  });

  passForm = this.fb.nonNullable.group({
    password_actual: ['', [Validators.required, Validators.minLength(6)]],
    nueva_password: ['', [Validators.required, Validators.minLength(8)]],
  });

  constructor() {
    this.api.get<Perfil>('/perfil').subscribe((p) => {
      this.perfil.set(p);
      this.form.patchValue({
        nombres: p.nombres,
        apellidos: p.apellidos,
        telefono: p.telefono ?? '',
        direccion: p.direccion ?? '',
      });
    });
  }

  guardar() {
    if (this.form.invalid) return;
    this.api.put<Perfil>('/perfil', this.form.getRawValue()).subscribe({
      next: (p) => {
        this.perfil.set(p);
        this.msgOk.set('Perfil actualizado correctamente.');
        setTimeout(() => this.msgOk.set(null), 3000);
      },
      error: (err) => this.msgErr.set(err?.error?.detail ?? 'No se pudo actualizar'),
    });
  }

  cambiarPassword() {
    if (this.passForm.invalid) return;
    this.api.post('/perfil/cambiar-password', this.passForm.getRawValue()).subscribe({
      next: () => {
        this.msgOk.set('Contraseña actualizada.');
        this.passForm.reset({ password_actual: '', nueva_password: '' });
      },
      error: (err) => this.msgErr.set(err?.error?.detail ?? 'No se pudo cambiar la contraseña'),
    });
    void this.auth;
  }
}
