import { CommonModule } from '@angular/common';
import { Component, inject, signal } from '@angular/core';
import { FormBuilder, ReactiveFormsModule, Validators } from '@angular/forms';

import { ApiService } from '../../core/services/api.service';
import { Vehiculo } from '../../shared/models/dominio.model';

@Component({
  selector: 'app-vehiculos',
  standalone: true,
  imports: [CommonModule, ReactiveFormsModule],
  template: `
    <div class="toolbar">
      <div>
        <h1 class="page-title">Mis vehículos</h1>
        <p class="page-subtitle">Registra los vehículos que podrás reportar en una emergencia.</p>
      </div>
      <button class="btn btn-primary" (click)="toggleForm()">
        {{ showForm() ? 'Cancelar' : '+ Registrar vehículo' }}
      </button>
    </div>

    <div *ngIf="errorMsg()" class="alert alert-error">{{ errorMsg() }}</div>

    <div *ngIf="showForm()" class="card" style="margin-bottom:18px">
      <h3>Nuevo vehículo</h3>
      <form [formGroup]="form" (ngSubmit)="guardar()" class="grid form-grid">
        <div class="form-group">
          <label>Placa *</label>
          <input formControlName="placa" />
        </div>
        <div class="form-group">
          <label>Marca *</label>
          <input formControlName="marca" />
        </div>
        <div class="form-group">
          <label>Modelo *</label>
          <input formControlName="modelo" />
        </div>
        <div class="form-group">
          <label>Año *</label>
          <input type="number" formControlName="anio" />
        </div>
        <div class="form-group">
          <label>Color</label>
          <input formControlName="color" />
        </div>
        <div class="form-group">
          <label>Combustible *</label>
          <select formControlName="combustible">
            <option value="gasolina">Gasolina</option>
            <option value="diesel">Diesel</option>
            <option value="gas">Gas</option>
            <option value="electrico">Eléctrico</option>
            <option value="hibrido">Híbrido</option>
          </select>
        </div>
        <div class="form-group">
          <label>Kilometraje</label>
          <input type="number" formControlName="kilometraje" />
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
          <th>Placa</th>
          <th>Vehículo</th>
          <th>Año</th>
          <th>Combustible</th>
          <th>Estado</th>
          <th></th>
        </tr>
      </thead>
      <tbody>
        <tr *ngFor="let v of vehiculos()">
          <td><strong>{{ v.placa }}</strong></td>
          <td>{{ v.marca }} {{ v.modelo }} <small style="color:var(--color-text-muted)">— {{ v.color }}</small></td>
          <td>{{ v.anio }}</td>
          <td><span class="badge badge-info">{{ v.combustible }}</span></td>
          <td>
            <span class="badge" [class.badge-success]="v.activo" [class.badge-neutral]="!v.activo">
              {{ v.activo ? 'Activo' : 'Inactivo' }}
            </span>
          </td>
          <td>
            <button class="btn btn-ghost" (click)="desactivar(v)" *ngIf="v.activo">Desactivar</button>
          </td>
        </tr>
        <tr *ngIf="!vehiculos().length">
          <td colspan="6" style="text-align:center; padding:24px">Aún no has registrado vehículos.</td>
        </tr>
      </tbody>
    </table>
  `,
  styles: [`.form-grid { grid-template-columns: repeat(2,1fr); } @media(max-width:700px){.form-grid{grid-template-columns:1fr}}`],
})
export class VehiculosComponent {
  private api = inject(ApiService);
  private fb = inject(FormBuilder);

  vehiculos = signal<Vehiculo[]>([]);
  showForm = signal(false);
  errorMsg = signal<string | null>(null);

  form = this.fb.nonNullable.group({
    placa: ['', [Validators.required, Validators.minLength(4)]],
    marca: ['', Validators.required],
    modelo: ['', Validators.required],
    anio: [new Date().getFullYear(), [Validators.required, Validators.min(1950)]],
    color: [''],
    combustible: ['gasolina', Validators.required],
    kilometraje: [0],
  });

  constructor() {
    this.cargar();
  }

  cargar() {
    this.api.get<Vehiculo[]>('/vehiculos').subscribe((v) => this.vehiculos.set(v));
  }

  toggleForm() {
    this.showForm.update((s) => !s);
    this.errorMsg.set(null);
  }

  guardar() {
    if (this.form.invalid) return;
    this.api.post<Vehiculo>('/vehiculos', this.form.getRawValue()).subscribe({
      next: () => {
        this.showForm.set(false);
        this.form.reset({
          placa: '', marca: '', modelo: '', anio: new Date().getFullYear(),
          color: '', combustible: 'gasolina', kilometraje: 0,
        });
        this.cargar();
      },
      error: (err) => this.errorMsg.set(err?.error?.detail ?? 'No se pudo registrar el vehículo'),
    });
  }

  desactivar(v: Vehiculo) {
    if (!confirm(`¿Desactivar vehículo ${v.placa}?`)) return;
    this.api.delete<Vehiculo>(`/vehiculos/${v.id}`).subscribe(() => this.cargar());
  }
}
