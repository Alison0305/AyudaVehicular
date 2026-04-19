import { CommonModule } from '@angular/common';
import { Component, inject, signal } from '@angular/core';

import { ApiService } from '../../core/services/api.service';
import { ReporteGeneral } from '../../shared/models/dominio.model';

@Component({
  selector: 'app-reportes',
  standalone: true,
  imports: [CommonModule],
  template: `
    <h1 class="page-title">Reportes y métricas</h1>
    <p class="page-subtitle">Visión consolidada del desempeño operativo.</p>

    <ng-container *ngIf="data() as r">
      <div class="grid grid-cards">
        <div class="card"><div class="lbl">Total incidentes</div><div class="val">{{ r.incidentes.total }}</div></div>
        <div class="card"><div class="lbl">Requieren revisión</div><div class="val">{{ r.incidentes.requieren_revision }}</div></div>
        <div class="card"><div class="lbl">Talleres totales</div><div class="val">{{ r.talleres.total_talleres }}</div></div>
        <div class="card"><div class="lbl">Talleres activos</div><div class="val">{{ r.talleres.activos }}</div></div>
        <div class="card"><div class="lbl">Tiempo promedio</div><div class="val">{{ r.tiempos.tiempo_promedio_min }} min</div></div>
        <div class="card"><div class="lbl">Pagado</div><div class="val">{{ r.pagos.total_pagado | number:'1.2-2' }} Bs</div></div>
        <div class="card"><div class="lbl">Pendiente</div><div class="val">{{ r.pagos.total_pendiente | number:'1.2-2' }} Bs</div></div>
        <div class="card"><div class="lbl">Pagos fallidos</div><div class="val">{{ r.pagos.total_fallidos }}</div></div>
      </div>

      <div class="grid two">
        <div class="card">
          <h3>Incidentes por categoría</h3>
          <div *ngFor="let kv of porCategoria()" class="bar-row">
            <span>{{ kv[0] }}</span>
            <div class="bar"><div [style.width.%]="pct(kv[1], r.incidentes.total)"></div></div>
            <strong>{{ kv[1] }}</strong>
          </div>
        </div>
        <div class="card">
          <h3>Incidentes por prioridad</h3>
          <div *ngFor="let kv of porPrioridad()" class="bar-row">
            <span>{{ kv[0] }}</span>
            <div class="bar"><div [style.width.%]="pct(kv[1], r.incidentes.total)" [class]="'p-' + kv[0]"></div></div>
            <strong>{{ kv[1] }}</strong>
          </div>
        </div>
      </div>
    </ng-container>
  `,
  styles: [
    `
      .lbl { font-size:12px; color: var(--color-text-soft); text-transform: uppercase; }
      .val { font-size: 26px; font-weight: 700; margin-top:4px; }
      .grid.two { grid-template-columns: 1fr 1fr; margin-top: 22px; }
      .bar-row { display:grid; grid-template-columns: 130px 1fr 60px; align-items:center; gap:12px; padding:6px 0; }
      .bar { height:10px; background: var(--color-surface-soft); border-radius:6px; overflow:hidden; }
      .bar > div { height:100%; background: var(--color-primary); }
      .bar > div.p-baja { background: #94a3b8; }
      .bar > div.p-media { background: #38bdf8; }
      .bar > div.p-alta { background: #f59e0b; }
      .bar > div.p-critica { background: #ef4444; }
      @media(max-width:760px){ .grid.two { grid-template-columns:1fr; } }
    `,
  ],
})
export class ReportesComponent {
  private api = inject(ApiService);
  data = signal<ReporteGeneral | null>(null);

  constructor() {
    this.api.get<ReporteGeneral>('/reportes/general').subscribe((r) => this.data.set(r));
  }

  porCategoria = () => Object.entries(this.data()?.incidentes.por_categoria ?? {});
  porPrioridad = () => Object.entries(this.data()?.incidentes.por_prioridad ?? {});

  pct(v: number, total: number): number {
    return total > 0 ? Math.round((v / total) * 100) : 0;
  }
}
