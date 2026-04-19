import { CommonModule } from '@angular/common';
import { Component, inject, signal } from '@angular/core';
import { FormBuilder, ReactiveFormsModule, Validators } from '@angular/forms';

import { ApiService } from '../../core/services/api.service';
import { Rol, Usuario } from '../../shared/models/dominio.model';

@Component({
  selector: 'app-usuarios',
  standalone: true,
  imports: [CommonModule, ReactiveFormsModule],
  template: `
    <div class="toolbar">
      <div>
        <h1 class="page-title">Usuarios</h1>
        <p class="page-subtitle">Gestión administrativa de cuentas del sistema.</p>
      </div>
      <button class="btn btn-primary" (click)="toggleForm()">{{ showForm() ? 'Cancelar' : '+ Nuevo usuario' }}</button>
    </div>

    <div *ngIf="errorMsg()" class="alert alert-error">{{ errorMsg() }}</div>

    <div *ngIf="showForm()" class="card" style="margin-bottom: 20px">
      <h3>Crear usuario</h3>
      <form [formGroup]="form" (ngSubmit)="crear()" class="form-grid">
        <div class="form-group">
          <label>Username</label>
          <input formControlName="username" />
        </div>
        <div class="form-group">
          <label>Email</label>
          <input type="email" formControlName="email" />
        </div>
        <div class="form-group">
          <label>Contraseña</label>
          <input type="password" formControlName="password" />
        </div>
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
          <label>Rol</label>
          <select formControlName="rol_id">
            <option [ngValue]="null">— Sin rol —</option>
            <option *ngFor="let r of roles()" [ngValue]="r.id">{{ r.nombre }}</option>
          </select>
        </div>
        <div style="grid-column: 1/-1; display:flex; gap:12px; justify-content:flex-end">
          <button class="btn btn-ghost" type="button" (click)="toggleForm()">Cancelar</button>
          <button class="btn btn-primary" type="submit" [disabled]="form.invalid">Guardar</button>
        </div>
      </form>
    </div>

    <table class="data-table">
      <thead>
        <tr>
          <th>Usuario</th>
          <th>Email</th>
          <th>Rol</th>
          <th>Estado</th>
          <th>Último login</th>
          <th></th>
        </tr>
      </thead>
      <tbody>
        <tr *ngFor="let u of usuarios()">
          <td>
            <strong>{{ u.nombres }} {{ u.apellidos }}</strong><br />
            <small>{{ u.username }}</small>
          </td>
          <td>{{ u.email }}</td>
          <td><span class="badge badge-primary">{{ u.rol_nombre || '—' }}</span></td>
          <td>
            <span class="badge" [class.badge-success]="u.activo" [class.badge-neutral]="!u.activo">
              {{ u.activo ? 'Activo' : 'Inactivo' }}
            </span>
          </td>
          <td>{{ u.ultimo_login ? (u.ultimo_login | date:'short') : 'Nunca' }}</td>
          <td>
            <button *ngIf="u.activo" class="btn btn-ghost" (click)="desactivar(u)">Desactivar</button>
          </td>
        </tr>
        <tr *ngIf="!usuarios().length">
          <td colspan="6" style="text-align:center; padding: 24px">Sin usuarios</td>
        </tr>
      </tbody>
    </table>
  `,
  styles: [
    `
      .form-grid { display: grid; grid-template-columns: repeat(2, 1fr); gap: 14px 18px; }
      @media (max-width: 700px) { .form-grid { grid-template-columns: 1fr; } }
    `,
  ],
})
export class UsuariosComponent {
  private api = inject(ApiService);
  private fb = inject(FormBuilder);

  usuarios = signal<Usuario[]>([]);
  roles = signal<Rol[]>([]);
  showForm = signal(false);
  errorMsg = signal<string | null>(null);

  form = this.fb.nonNullable.group({
    username: ['', [Validators.required, Validators.minLength(3)]],
    email: ['', [Validators.required, Validators.email]],
    password: ['', [Validators.required, Validators.minLength(8)]],
    nombres: ['', Validators.required],
    apellidos: ['', Validators.required],
    telefono: [''],
    rol_id: [null as number | null],
  });

  constructor() {
    this.cargar();
    this.api.get<Rol[]>('/roles-permisos/roles').subscribe((r) => this.roles.set(r));
  }

  cargar() {
    this.api.get<Usuario[]>('/usuarios').subscribe((res) => this.usuarios.set(res));
  }

  toggleForm() {
    this.showForm.update((v) => !v);
    this.errorMsg.set(null);
  }

  crear() {
    if (this.form.invalid) {
      this.form.markAllAsTouched();
      return;
    }
    this.api.post<Usuario>('/usuarios', this.form.getRawValue()).subscribe({
      next: () => {
        this.showForm.set(false);
        this.form.reset({ username: '', email: '', password: '', nombres: '', apellidos: '', telefono: '', rol_id: null });
        this.cargar();
      },
      error: (err) => this.errorMsg.set(err?.error?.detail ?? 'No se pudo crear el usuario'),
    });
  }

  desactivar(u: Usuario) {
    if (!confirm(`¿Desactivar usuario ${u.username}?`)) return;
    this.api.delete<Usuario>(`/usuarios/${u.id}`).subscribe(() => this.cargar());
  }
}
