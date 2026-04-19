import { CommonModule } from '@angular/common';
import { Component, inject, signal } from '@angular/core';
import { FormsModule } from '@angular/forms';

import { ApiService } from '../../core/services/api.service';
import { Permiso, Rol } from '../../shared/models/dominio.model';

@Component({
  selector: 'app-roles-permisos',
  standalone: true,
  imports: [CommonModule, FormsModule],
  template: `
    <h1 class="page-title">Roles y permisos</h1>
    <p class="page-subtitle">Configura qué puede hacer cada rol del sistema.</p>

    <div *ngIf="msg()" class="alert alert-success">{{ msg() }}</div>

    <div class="grid two">
      <div class="card">
        <h3>Roles</h3>
        <div *ngFor="let r of roles()" class="rol-row" [class.activo]="seleccionado()?.id === r.id" (click)="seleccionar(r)">
          <div>
            <strong>{{ r.nombre }}</strong>
            <small>{{ r.descripcion }}</small>
          </div>
          <span class="badge badge-info">{{ r.permisos.length }} permisos</span>
        </div>
      </div>

      <div class="card" *ngIf="seleccionado() as r">
        <h3>Permisos de {{ r.nombre }}</h3>
        <div *ngFor="let p of permisos()" class="perm-row">
          <label>
            <input type="checkbox" [checked]="esta(p.id)" (change)="toggle(p.id, $event)" />
            <span>
              <strong>{{ p.codigo }}</strong>
              <small>{{ p.descripcion }} · {{ p.modulo }}</small>
            </span>
          </label>
        </div>
        <div style="margin-top:14px; display:flex; justify-content:flex-end; gap:8px">
          <button class="btn btn-primary" (click)="guardar()">Guardar cambios</button>
        </div>
      </div>
    </div>
  `,
  styles: [
    `
      .grid.two { grid-template-columns: 1fr 2fr; gap:18px; }
      .rol-row { display:flex; justify-content:space-between; align-items:center; padding:12px 14px; border-radius:10px; cursor:pointer; transition:background .15s; }
      .rol-row:hover { background: var(--color-surface-soft); }
      .rol-row.activo { background: var(--color-primary-soft); border-left: 3px solid var(--color-primary); }
      .rol-row small { display:block; color: var(--color-text-soft); font-size:12px; }
      .perm-row { padding: 8px 4px; border-bottom: 1px dashed var(--color-border); }
      .perm-row label { display:flex; gap:10px; align-items:flex-start; cursor:pointer; }
      .perm-row small { display:block; color: var(--color-text-muted); font-size:12px; }
      @media(max-width:880px){ .grid.two { grid-template-columns:1fr; } }
    `,
  ],
})
export class RolesPermisosComponent {
  private api = inject(ApiService);

  roles = signal<Rol[]>([]);
  permisos = signal<Permiso[]>([]);
  seleccionado = signal<Rol | null>(null);
  permisosSeleccionados = signal<Set<number>>(new Set());
  msg = signal<string | null>(null);

  constructor() {
    this.cargar();
    this.api.get<Permiso[]>('/roles-permisos/permisos').subscribe((p) => this.permisos.set(p));
  }

  cargar() {
    this.api.get<Rol[]>('/roles-permisos/roles').subscribe((r) => this.roles.set(r));
  }

  seleccionar(r: Rol) {
    this.seleccionado.set(r);
    this.permisosSeleccionados.set(new Set(r.permisos.map((p) => p.id)));
  }

  esta(id: number): boolean {
    return this.permisosSeleccionados().has(id);
  }

  toggle(id: number, evt: Event) {
    const checked = (evt.target as HTMLInputElement).checked;
    const set = new Set(this.permisosSeleccionados());
    if (checked) set.add(id); else set.delete(id);
    this.permisosSeleccionados.set(set);
  }

  guardar() {
    const r = this.seleccionado();
    if (!r) return;
    this.api
      .put<Rol>(`/roles-permisos/roles/${r.id}`, {
        permisos_ids: Array.from(this.permisosSeleccionados()),
      })
      .subscribe(() => {
        this.msg.set('Permisos actualizados.');
        setTimeout(() => this.msg.set(null), 3000);
        this.cargar();
      });
  }
}
