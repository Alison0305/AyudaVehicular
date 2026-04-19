import { CommonModule } from '@angular/common';
import { Component, inject, signal } from '@angular/core';
import { FormBuilder, ReactiveFormsModule, Validators } from '@angular/forms';

import { ApiService } from '../../core/services/api.service';
import { Comunicacion } from '../../shared/models/dominio.model';

@Component({
  selector: 'app-comunicaciones',
  standalone: true,
  imports: [CommonModule, ReactiveFormsModule],
  template: `
    <div class="toolbar">
      <div>
        <h1 class="page-title">Comunicaciones</h1>
        <p class="page-subtitle">Mensajes y notificaciones del sistema.</p>
      </div>
      <button class="btn btn-outline" (click)="toggleNoLeidos()">
        {{ soloNoLeidos() ? 'Ver todos' : 'Solo no leídos' }}
      </button>
    </div>

    <div class="grid two">
      <div class="card lista">
        <div *ngFor="let c of mensajes()" class="msg" [class.no-leido]="!c.leido" (click)="abrir(c)">
          <div class="msg-head">
            <span class="badge"
                  [class.badge-info]="c.tipo === 'mensaje'"
                  [class.badge-warning]="c.tipo === 'notificacion'"
                  [class.badge-primary]="c.tipo === 'cambio_estado'"
                  [class.badge-danger]="c.tipo === 'alerta'">
              {{ c.tipo }}
            </span>
            <small>{{ c.creado_en | date:'short' }}</small>
          </div>
          <div class="msg-asunto">{{ c.asunto || '(sin asunto)' }}</div>
          <div class="msg-body">{{ c.mensaje }}</div>
        </div>
        <div *ngIf="!mensajes().length" class="card" style="text-align:center; padding:24px">Sin mensajes</div>
      </div>

      <div class="card">
        <h3>Enviar mensaje</h3>
        <form [formGroup]="form" (ngSubmit)="enviar()">
          <div class="form-group">
            <label>Destinatario (id)</label>
            <input type="number" formControlName="destinatario_id" />
          </div>
          <div class="form-group">
            <label>Tipo</label>
            <select formControlName="tipo">
              <option value="mensaje">Mensaje</option>
              <option value="notificacion">Notificación</option>
              <option value="alerta">Alerta</option>
            </select>
          </div>
          <div class="form-group">
            <label>Asunto</label>
            <input formControlName="asunto" />
          </div>
          <div class="form-group">
            <label>Mensaje</label>
            <textarea rows="4" formControlName="mensaje"></textarea>
          </div>
          <button class="btn btn-primary" [disabled]="form.invalid">Enviar</button>
        </form>
      </div>
    </div>
  `,
  styles: [
    `
      .grid.two { grid-template-columns: 2fr 1fr; gap:18px; }
      .lista { padding: 0; max-height: 70vh; overflow-y:auto; }
      .msg { padding: 14px 18px; border-bottom: 1px solid var(--color-border); cursor: pointer; transition: background .15s; }
      .msg:hover { background: var(--color-surface-soft); }
      .msg.no-leido { border-left: 3px solid var(--color-primary); background: var(--color-primary-soft); }
      .msg-head { display:flex; justify-content:space-between; align-items:center; margin-bottom:6px; }
      .msg-asunto { font-weight:600; }
      .msg-body { color: var(--color-text-soft); font-size:13px; margin-top:4px; }
      @media(max-width:880px){ .grid.two { grid-template-columns:1fr; } }
    `,
  ],
})
export class ComunicacionesComponent {
  private api = inject(ApiService);
  private fb = inject(FormBuilder);

  mensajes = signal<Comunicacion[]>([]);
  soloNoLeidos = signal(false);

  form = this.fb.nonNullable.group({
    destinatario_id: [null as number | null, Validators.required],
    tipo: ['mensaje'],
    asunto: [''],
    mensaje: ['', Validators.required],
  });

  constructor() {
    this.cargar();
  }

  cargar() {
    this.api.get<Comunicacion[]>('/comunicaciones', { solo_no_leidos: this.soloNoLeidos() })
      .subscribe((r) => this.mensajes.set(r));
  }

  toggleNoLeidos() {
    this.soloNoLeidos.update((v) => !v);
    this.cargar();
  }

  abrir(c: Comunicacion) {
    if (c.leido) return;
    this.api.post(`/comunicaciones/${c.id}/leer`, {}).subscribe(() => this.cargar());
  }

  enviar() {
    if (this.form.invalid) return;
    this.api.post('/comunicaciones', this.form.getRawValue()).subscribe(() => {
      this.form.reset({ destinatario_id: null, tipo: 'mensaje', asunto: '', mensaje: '' });
      this.cargar();
    });
  }
}
