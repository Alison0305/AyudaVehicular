import { CommonModule } from '@angular/common';
import { Component, computed, inject } from '@angular/core';
import { RouterLink, RouterLinkActive } from '@angular/router';

import { AuthService } from '../../core/services/auth.service';
import { SidebarService } from '../../core/services/sidebar.service';

@Component({
  selector: 'app-sidebar',
  standalone: true,
  imports: [CommonModule, RouterLink, RouterLinkActive],
  template: `
    <aside class="sidebar">
      <div class="brand">
        <div class="brand-logo">AV</div>
        <div>
          <div class="brand-title">AyudaVehicular</div>
          <div class="brand-subtitle">Gestión Inteligente</div>
        </div>
      </div>

      <div class="role-pill" *ngIf="auth.rol(); let r">{{ r }}</div>

      <nav>
        <a
          *ngFor="let item of menu()"
          [routerLink]="item.route"
          routerLinkActive="active"
          [routerLinkActiveOptions]="{ exact: item.route === '/dashboard' }"
        >
          <span class="icon">{{ item.icon }}</span>
          <span>{{ item.label }}</span>
        </a>
      </nav>

      <button class="logout" (click)="auth.logout()">
        <span class="icon">⏻</span> Cerrar sesión
      </button>
    </aside>
  `,
  styles: [
    `
      .sidebar {
        width: var(--sidebar-width);
        height: 100vh;
        background: linear-gradient(180deg, #0f172a 0%, #1e3a8a 100%);
        color: #e2e8f0;
        position: fixed;
        top: 0;
        left: 0;
        padding: 22px 16px;
        display: flex;
        flex-direction: column;
        gap: 18px;
        box-shadow: var(--shadow-md);
        z-index: 50;
      }
      .brand { display: flex; align-items: center; gap: 12px; padding: 4px 6px 12px; }
      .brand-logo {
        width: 42px; height: 42px; border-radius: 12px;
        background: linear-gradient(135deg, #3b82f6, #60a5fa);
        display: grid; place-items: center; font-weight: 800;
        color: #fff; box-shadow: var(--shadow-md);
      }
      .brand-title { font-weight: 700; font-size: 15px; }
      .brand-subtitle { font-size: 11px; color: #94a3b8; }

      .role-pill {
        align-self: flex-start;
        padding: 4px 10px;
        background: rgba(96,165,250,.15);
        color: #93c5fd;
        font-size: 11px;
        font-weight: 600;
        border-radius: 999px;
        text-transform: uppercase;
        letter-spacing: .04em;
      }

      nav { display: flex; flex-direction: column; gap: 2px; flex: 1; overflow-y: auto; }
      nav a {
        display: flex; align-items: center; gap: 12px;
        padding: 11px 12px; border-radius: 10px;
        color: #cbd5e1; font-size: 13.5px; font-weight: 500;
        transition: background .15s, color .15s;
      }
      nav a:hover { background: rgba(255,255,255,.06); color: #fff; }
      nav a.active {
        background: rgba(59,130,246,.18);
        color: #fff;
        box-shadow: inset 3px 0 0 #60a5fa;
      }
      .icon { width: 22px; text-align: center; font-size: 16px; }

      .logout {
        background: rgba(239,68,68,.14);
        color: #fca5a5;
        padding: 10px 12px;
        border-radius: 10px;
        font-weight: 600;
        display: flex; align-items: center; gap: 12px;
      }
      .logout:hover { background: rgba(239,68,68,.24); color: #fff; }

      @media (max-width: 900px) {
        .sidebar { transform: translateX(-100%); transition: transform .25s; }
      }
    `,
  ],
})
export class SidebarComponent {
  auth = inject(AuthService);
  private sidebar = inject(SidebarService);

  menu = computed(() => this.sidebar.buildForRole(this.auth.rol()));
}
