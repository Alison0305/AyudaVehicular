import { CommonModule } from '@angular/common';
import { Component, inject, signal } from '@angular/core';
import { FormsModule } from '@angular/forms';

import { ApiService } from '../../core/services/api.service';
import { Bitacora } from '../../shared/models/dominio.model';

@Component({
  selector: 'app-bitacora',
  standalone: true,
  imports: [CommonModule, FormsModule],
  template: `
    <h1 class="page-title">Bitácora del sistema</h1>
    <p class="page-subtitle">Trazabilidad de acciones sensibles realizadas en la plataforma.</p>

    <div class="card filtros">
      <input [(ngModel)]="modulo" (change)="cargar()" placeholder="Filtrar por módulo" />
      <input [(ngModel)]="accion" (change)="cargar()" placeholder="Filtrar por acción" />
      <input type="number" [(ngModel)]="usuarioId" (change)="cargar()" placeholder="Usuario id" />
    </div>

    <table class="data-table">
      <thead>
        <tr>
          <th>Fecha</th>
          <th>Usuario</th>
          <th>Módulo</th>
          <th>Acción</th>
          <th>Descripción</th>
          <th>IP</th>
        </tr>
      </thead>
      <tbody>
        <tr *ngFor="let b of registros()">
          <td>{{ b.creado_en | date:'short' }}</td>
          <td>{{ b.usuario_id ?? '—' }}</td>
          <td><span class="badge badge-neutral">{{ b.modulo }}</span></td>
          <td><span class="badge badge-info">{{ b.accion }}</span></td>
          <td>{{ b.descripcion }}</td>
          <td>{{ b.ip_origen || '—' }}</td>
        </tr>
        <tr *ngIf="!registros().length">
          <td colspan="6" style="text-align:center; padding:24px">Sin registros</td>
        </tr>
      </tbody>
    </table>
  `,
  styles: [
    `
      .filtros { display:flex; gap:12px; margin-bottom:14px; }
      .filtros input { padding:8px 10px; border-radius:8px; border:1px solid var(--color-border); flex:1; }
    `,
  ],
})
export class BitacoraComponent {
  private api = inject(ApiService);
  registros = signal<Bitacora[]>([]);
  modulo = '';
  accion = '';
  usuarioId: number | null = null;

  constructor() {
    this.cargar();
  }

  cargar() {
    this.api
      .get<Bitacora[]>('/bitacora', {
        modulo: this.modulo,
        accion: this.accion,
        usuario_id: this.usuarioId,
      })
      .subscribe((r) => this.registros.set(r));
  }
}
