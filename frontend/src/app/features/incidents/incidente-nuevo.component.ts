import { CommonModule } from '@angular/common';
import { Component, inject, signal } from '@angular/core';
import { FormBuilder, FormsModule, ReactiveFormsModule, Validators } from '@angular/forms';
import { Router } from '@angular/router';

import { ApiService } from '../../core/services/api.service';
import { Incidente, Vehiculo } from '../../shared/models/dominio.model';

interface EvidenciaForm {
  tipo: string;
  url: string;
  descripcion?: string;
}

@Component({
  selector: 'app-incidente-nuevo',
  standalone: true,
  imports: [CommonModule, ReactiveFormsModule, FormsModule],
  template: `
    <h1 class="page-title">Reportar emergencia vehicular</h1>
    <p class="page-subtitle">Completa los datos. Si tienes audio, imagen o ubicación, súmalos para acelerar la atención.</p>

    <div *ngIf="errorMsg()" class="alert alert-error">{{ errorMsg() }}</div>
    <div *ngIf="okMsg()" class="alert alert-success">{{ okMsg() }}</div>

    <form [formGroup]="form" (ngSubmit)="enviar()" class="card form-grid">
      <div class="form-group">
        <label>Vehículo *</label>
        <select formControlName="vehiculo_id">
          <option [ngValue]="null">— Selecciona —</option>
          <option *ngFor="let v of vehiculos()" [ngValue]="v.id">
            {{ v.placa }} — {{ v.marca }} {{ v.modelo }}
          </option>
        </select>
      </div>

      <div class="form-group">
        <label>Categoría *</label>
        <select formControlName="categoria">
          <option *ngFor="let c of categorias" [value]="c">{{ c }}</option>
        </select>
      </div>

      <div class="form-group">
        <label>Prioridad *</label>
        <select formControlName="prioridad">
          <option value="baja">Baja</option>
          <option value="media">Media</option>
          <option value="alta">Alta</option>
          <option value="critica">Crítica</option>
        </select>
      </div>

      <div class="form-group">
        <label>Canal de origen</label>
        <select formControlName="canal_origen">
          <option value="web">Web</option>
          <option value="movil">Móvil</option>
          <option value="telefono">Teléfono</option>
          <option value="whatsapp">WhatsApp</option>
        </select>
      </div>

      <div class="form-group" style="grid-column:1/-1">
        <label>Título *</label>
        <input formControlName="titulo" placeholder="Ej. No enciende el vehículo" />
      </div>

      <div class="form-group" style="grid-column:1/-1">
        <label>Descripción</label>
        <textarea rows="4" formControlName="descripcion"></textarea>
      </div>

      <div class="form-group">
        <label>Latitud</label>
        <input type="number" formControlName="latitud" />
      </div>
      <div class="form-group">
        <label>Longitud</label>
        <input type="number" formControlName="longitud" />
      </div>
      <div class="form-group" style="grid-column:1/-1">
        <label>Referencia de dirección</label>
        <input formControlName="direccion_referencia" />
        <button type="button" class="btn btn-ghost" style="margin-top:8px; align-self:flex-start" (click)="usarUbicacion()">
          📍 Usar mi ubicación
        </button>
      </div>

      <div class="form-group" style="grid-column:1/-1">
        <label>Transcripción de audio</label>
        <textarea rows="2" formControlName="transcripcion_audio"></textarea>
      </div>

      <div class="form-group">
        <label>Confianza IA (0–1)</label>
        <input type="number" min="0" max="1" step="0.01" formControlName="confianza_ia" />
        <small style="color: var(--color-text-muted)">Si es &lt; 0.6 el caso se marca para revisión manual.</small>
      </div>

      <div class="evidencias" style="grid-column:1/-1">
        <h3>Evidencias</h3>
        <div class="ev-row" *ngFor="let e of evidencias(); let i = index">
          <select [(ngModel)]="e.tipo" name="tipo{{i}}" [ngModelOptions]="{standalone:true}">
            <option value="imagen">Imagen</option>
            <option value="audio">Audio</option>
            <option value="video">Video</option>
            <option value="texto">Texto</option>
            <option value="documento">Documento</option>
          </select>
          <input [(ngModel)]="e.url" name="url{{i}}" [ngModelOptions]="{standalone:true}" placeholder="URL o referencia" />
          <input [(ngModel)]="e.descripcion" name="desc{{i}}" [ngModelOptions]="{standalone:true}" placeholder="Descripción" />
          <button type="button" class="btn btn-ghost" (click)="quitarEvidencia(i)">✕</button>
        </div>
        <button type="button" class="btn btn-outline" (click)="agregarEvidencia()">+ Añadir evidencia</button>
      </div>

      <div style="grid-column:1/-1; display:flex; gap:12px; justify-content:flex-end">
        <button type="button" class="btn btn-ghost" (click)="cancelar()">Cancelar</button>
        <button type="submit" class="btn btn-primary" [disabled]="form.invalid || enviando()">
          {{ enviando() ? 'Enviando…' : 'Reportar emergencia' }}
        </button>
      </div>
    </form>
  `,
  styles: [
    `
      .form-grid { display:grid; grid-template-columns: repeat(2,1fr); gap:14px 18px; }
      .ev-row { display:grid; grid-template-columns: 130px 1fr 1fr auto; gap:8px; margin-bottom:8px; }
      .evidencias h3 { margin: 6px 0 12px; }
      @media(max-width:760px){ .form-grid { grid-template-columns:1fr; } .ev-row { grid-template-columns: 1fr; } }
    `,
  ],
})
export class IncidenteNuevoComponent {
  private api = inject(ApiService);
  private fb = inject(FormBuilder);
  private router = inject(Router);

  vehiculos = signal<Vehiculo[]>([]);
  evidencias = signal<EvidenciaForm[]>([]);
  enviando = signal(false);
  errorMsg = signal<string | null>(null);
  okMsg = signal<string | null>(null);

  categorias = ['mecanico', 'electrico', 'llanta', 'bateria', 'combustible', 'accidente', 'remolque', 'otro'];

  form = this.fb.nonNullable.group({
    vehiculo_id: [null as number | null, Validators.required],
    titulo: ['', [Validators.required, Validators.minLength(4)]],
    descripcion: [''],
    categoria: ['mecanico', Validators.required],
    prioridad: ['media', Validators.required],
    canal_origen: ['web'],
    latitud: [null as number | null],
    longitud: [null as number | null],
    direccion_referencia: [''],
    transcripcion_audio: [''],
    confianza_ia: [null as number | null],
  });

  constructor() {
    this.api.get<Vehiculo[]>('/vehiculos').subscribe((v) => this.vehiculos.set(v.filter((x) => x.activo)));
  }

  agregarEvidencia() {
    this.evidencias.update((list) => [...list, { tipo: 'imagen', url: '', descripcion: '' }]);
  }
  quitarEvidencia(i: number) {
    this.evidencias.update((list) => list.filter((_, idx) => idx !== i));
  }

  usarUbicacion() {
    if (!navigator.geolocation) return;
    navigator.geolocation.getCurrentPosition((pos) => {
      this.form.patchValue({ latitud: pos.coords.latitude, longitud: pos.coords.longitude });
    });
  }

  enviar() {
    if (this.form.invalid) {
      this.form.markAllAsTouched();
      return;
    }
    this.enviando.set(true);
    const payload = {
      ...this.form.getRawValue(),
      evidencias: this.evidencias().filter((e) => e.url),
    };
    this.api.post<Incidente>('/incidentes', payload).subscribe({
      next: () => {
        this.enviando.set(false);
        this.okMsg.set('Emergencia reportada correctamente. Serás notificado del avance.');
        setTimeout(() => this.router.navigate(['/incidentes']), 1200);
      },
      error: (err) => {
        this.enviando.set(false);
        this.errorMsg.set(err?.error?.detail ?? 'No se pudo reportar la emergencia');
      },
    });
  }

  cancelar() {
    this.router.navigate(['/incidentes']);
  }
}
