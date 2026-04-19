import { CommonModule } from '@angular/common';
import { Component, inject, signal } from '@angular/core';
import { FormBuilder, ReactiveFormsModule, Validators } from '@angular/forms';

import { ApiService } from '../../core/services/api.service';
import { Taller, Tecnico } from '../../shared/models/dominio.model';

@Component({
  selector: 'app-talleres',
  standalone: true,
  imports: [CommonModule, ReactiveFormsModule],
  template: `
    <div class="toolbar">
      <div>
        <h1 class="page-title">Talleres y técnicos</h1>
        <p class="page-subtitle">Administra la red operativa de atención.</p>
      </div>
      <button class="btn btn-primary" (click)="toggleForm()">{{ showForm() ? 'Cancelar' : '+ Nuevo taller' }}</button>
    </div>

    <div *ngIf="errorMsg()" class="alert alert-error">{{ errorMsg() }}</div>

    <div *ngIf="showForm()" class="card" style="margin-bottom:18px">
      <h3>Registrar taller</h3>
      <form [formGroup]="form" (ngSubmit)="crear()" class="form-grid">
        <div class="form-group">
          <label>Nombre *</label>
          <input formControlName="nombre" />
        </div>
        <div class="form-group">
          <label>NIT</label>
          <input formControlName="nit" />
        </div>
        <div class="form-group">
          <label>Email *</label>
          <input type="email" formControlName="email" />
        </div>
        <div class="form-group">
          <label>Contraseña *</label>
          <input type="password" formControlName="password" />
        </div>
        <div class="form-group">
          <label>Teléfono</label>
          <input formControlName="telefono" />
        </div>
        <div class="form-group">
          <label>Dirección</label>
          <input formControlName="direccion" />
        </div>
        <div class="form-group">
          <label>Latitud</label>
          <input type="number" formControlName="latitud" />
        </div>
        <div class="form-group">
          <label>Longitud</label>
          <input type="number" formControlName="longitud" />
        </div>
        <div class="form-group">
          <label>Radio de cobertura (km)</label>
          <input type="number" formControlName="radio_cobertura_km" />
        </div>
        <div class="form-group">
          <label>Estado operativo</label>
          <select formControlName="estado_operativo">
            <option value="activo">Activo</option>
            <option value="inactivo">Inactivo</option>
            <option value="suspendido">Suspendido</option>
          </select>
        </div>
        <div style="grid-column:1/-1; display:flex; gap:12px; justify-content:flex-end">
          <button type="button" class="btn btn-ghost" (click)="toggleForm()">Cancelar</button>
          <button class="btn btn-primary" type="submit" [disabled]="form.invalid">Guardar</button>
        </div>
      </form>
    </div>

    <div class="grid taller-grid">
      <div *ngFor="let t of talleres()" class="card taller-card">
        <div class="head">
          <h3>{{ t.nombre }}</h3>
          <span class="badge" [class.badge-success]="t.estado_operativo === 'activo'"
                [class.badge-warning]="t.estado_operativo === 'suspendido'"
                [class.badge-neutral]="t.estado_operativo === 'inactivo'">
            {{ t.estado_operativo }}
          </span>
        </div>
        <div class="row"><span>Email</span><strong>{{ t.email }}</strong></div>
        <div class="row"><span>Teléfono</span><strong>{{ t.telefono || '—' }}</strong></div>
        <div class="row"><span>Cobertura</span><strong>{{ t.radio_cobertura_km }} km</strong></div>

        <button class="btn btn-outline btn-block" (click)="cargarTecnicos(t)">
          {{ tallerSeleccionado()?.id === t.id ? 'Ocultar técnicos' : 'Ver técnicos' }}
        </button>

        <div *ngIf="tallerSeleccionado()?.id === t.id" class="tecnicos">
          <h4>Técnicos</h4>
          <div *ngIf="!tecnicos().length" class="muted">Sin técnicos asignados.</div>
          <div *ngFor="let tec of tecnicos()" class="tecnico-row">
            <div>
              <strong>Técnico #{{ tec.id }}</strong>
              <small>Usuario {{ tec.usuario_id }}</small>
            </div>
            <span class="badge"
                  [class.badge-success]="tec.disponibilidad === 'disponible'"
                  [class.badge-warning]="tec.disponibilidad === 'ocupado'"
                  [class.badge-neutral]="tec.disponibilidad === 'fuera_servicio'">
              {{ tec.disponibilidad }}
            </span>
          </div>
        </div>
      </div>
    </div>
  `,
  styles: [
    `
      .form-grid { display:grid; grid-template-columns: repeat(2,1fr); gap:14px 18px; }
      .taller-grid { grid-template-columns: repeat(auto-fill, minmax(320px,1fr)); }
      .taller-card .head { display:flex; justify-content:space-between; align-items:center; margin-bottom:12px; }
      .taller-card h3 { margin:0; }
      .row { display:flex; justify-content:space-between; padding:6px 0; border-bottom:1px dashed var(--color-border); font-size: 13px; }
      .tecnicos { margin-top:14px; }
      .tecnico-row { display:flex; justify-content:space-between; align-items:center; padding:8px 10px; background: var(--color-surface-soft); border-radius:8px; margin-bottom:6px; }
      .muted { color: var(--color-text-muted); font-size: 12px; }
      @media(max-width:700px){ .form-grid { grid-template-columns:1fr; } }
    `,
  ],
})
export class TalleresComponent {
  private api = inject(ApiService);
  private fb = inject(FormBuilder);

  talleres = signal<Taller[]>([]);
  tecnicos = signal<Tecnico[]>([]);
  tallerSeleccionado = signal<Taller | null>(null);
  showForm = signal(false);
  errorMsg = signal<string | null>(null);

  form = this.fb.nonNullable.group({
    nombre: ['', Validators.required],
    nit: [''],
    email: ['', [Validators.required, Validators.email]],
    password: ['', [Validators.required, Validators.minLength(8)]],
    telefono: [''],
    direccion: [''],
    latitud: [null as number | null],
    longitud: [null as number | null],
    radio_cobertura_km: [10],
    estado_operativo: ['activo'],
  });

  constructor() {
    this.cargar();
  }

  cargar() {
    this.api.get<Taller[]>('/talleres').subscribe((r) => this.talleres.set(r));
  }

  cargarTecnicos(t: Taller) {
    if (this.tallerSeleccionado()?.id === t.id) {
      this.tallerSeleccionado.set(null);
      return;
    }
    this.tallerSeleccionado.set(t);
    this.api.get<Tecnico[]>(`/talleres/${t.id}/tecnicos`).subscribe((r) => this.tecnicos.set(r));
  }

  toggleForm() {
    this.showForm.update((s) => !s);
    this.errorMsg.set(null);
  }

  crear() {
    if (this.form.invalid) return;
    this.api.post<Taller>('/talleres', this.form.getRawValue()).subscribe({
      next: () => {
        this.showForm.set(false);
        this.form.reset({
          nombre: '', nit: '', email: '', password: '', telefono: '', direccion: '',
          latitud: null, longitud: null, radio_cobertura_km: 10, estado_operativo: 'activo',
        });
        this.cargar();
      },
      error: (err) => this.errorMsg.set(err?.error?.detail ?? 'No se pudo crear el taller'),
    });
  }
}
