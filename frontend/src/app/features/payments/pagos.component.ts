import { CommonModule } from '@angular/common';
import { Component, inject, signal } from '@angular/core';
import { FormBuilder, ReactiveFormsModule, Validators } from '@angular/forms';

import { ApiService } from '../../core/services/api.service';
import { Pago } from '../../shared/models/dominio.model';

const ESTADO_BADGE: Record<string, string> = {
  pendiente: 'badge-warning',
  procesando: 'badge-info',
  pagado: 'badge-success',
  fallido: 'badge-danger',
  reembolsado: 'badge-neutral',
};

@Component({
  selector: 'app-pagos',
  standalone: true,
  imports: [CommonModule, ReactiveFormsModule],
  template: `
    <div class="toolbar">
      <div>
        <h1 class="page-title">Pagos</h1>
        <p class="page-subtitle">Registro y seguimiento de pagos por solicitudes atendidas.</p>
      </div>
      <button class="btn btn-primary" (click)="toggleForm()">{{ showForm() ? 'Cancelar' : '+ Registrar pago' }}</button>
    </div>

    <div *ngIf="errorMsg()" class="alert alert-error">{{ errorMsg() }}</div>

    <div *ngIf="showForm()" class="card" style="margin-bottom:18px">
      <h3>Registrar pago</h3>
      <form [formGroup]="form" (ngSubmit)="registrar()" class="form-grid">
        <div class="form-group">
          <label>Asignación (id)</label>
          <input type="number" formControlName="asignacion_id" />
        </div>
        <div class="form-group">
          <label>Monto (Bs)</label>
          <input type="number" step="0.01" formControlName="monto" />
        </div>
        <div class="form-group">
          <label>Método</label>
          <select formControlName="metodo">
            <option value="efectivo">Efectivo</option>
            <option value="tarjeta">Tarjeta</option>
            <option value="transferencia">Transferencia</option>
            <option value="qr">QR</option>
            <option value="billetera">Billetera</option>
          </select>
        </div>
        <div class="form-group">
          <label>Referencia externa</label>
          <input formControlName="referencia_externa" />
        </div>
        <div style="grid-column:1/-1; display:flex; gap:12px; justify-content:flex-end">
          <button type="button" class="btn btn-ghost" (click)="toggleForm()">Cancelar</button>
          <button class="btn btn-primary" type="submit" [disabled]="form.invalid">Guardar</button>
        </div>
      </form>
    </div>

    <table class="data-table">
      <thead>
        <tr>
          <th>#</th>
          <th>Asignación</th>
          <th>Monto</th>
          <th>Método</th>
          <th>Estado</th>
          <th>Referencia</th>
          <th>Fecha</th>
        </tr>
      </thead>
      <tbody>
        <tr *ngFor="let p of pagos()">
          <td>#{{ p.id }}</td>
          <td>#{{ p.asignacion_id }}</td>
          <td>{{ p.monto | number:'1.2-2' }} Bs</td>
          <td><span class="badge badge-info">{{ p.metodo }}</span></td>
          <td><span class="badge" [class]="ESTADO_BADGE[p.estado]">{{ p.estado }}</span></td>
          <td>{{ p.referencia_externa || '—' }}</td>
          <td>{{ p.creado_en | date:'short' }}</td>
        </tr>
        <tr *ngIf="!pagos().length">
          <td colspan="7" style="text-align:center;padding:24px">Sin pagos registrados</td>
        </tr>
      </tbody>
    </table>
  `,
  styles: [`.form-grid { display:grid; grid-template-columns: repeat(2,1fr); gap:14px 18px; } @media(max-width:700px){.form-grid{grid-template-columns:1fr}}`],
})
export class PagosComponent {
  private api = inject(ApiService);
  private fb = inject(FormBuilder);

  pagos = signal<Pago[]>([]);
  showForm = signal(false);
  errorMsg = signal<string | null>(null);
  ESTADO_BADGE = ESTADO_BADGE;

  form = this.fb.nonNullable.group({
    asignacion_id: [null as number | null, Validators.required],
    monto: [0, [Validators.required, Validators.min(0)]],
    metodo: ['efectivo', Validators.required],
    referencia_externa: [''],
  });

  constructor() { this.cargar(); }

  cargar() { this.api.get<Pago[]>('/pagos').subscribe((r) => this.pagos.set(r)); }

  toggleForm() { this.showForm.update((v) => !v); this.errorMsg.set(null); }

  registrar() {
    if (this.form.invalid) return;
    this.api.post<Pago>('/pagos', this.form.getRawValue()).subscribe({
      next: () => {
        this.showForm.set(false);
        this.form.reset({ asignacion_id: null, monto: 0, metodo: 'efectivo', referencia_externa: '' });
        this.cargar();
      },
      error: (err) => this.errorMsg.set(err?.error?.detail ?? 'No se pudo registrar el pago'),
    });
  }
}
