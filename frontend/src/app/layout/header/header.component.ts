import { CommonModule } from '@angular/common';
import { Component, inject } from '@angular/core';

import { AuthService } from '../../core/services/auth.service';

@Component({
  selector: 'app-header',
  standalone: true,
  imports: [CommonModule],
  template: `
    <header class="topbar">
      <div>
        <div class="hello">Bienvenido, {{ auth.currentUser()?.nombre_completo }}</div>
        <div class="role">{{ auth.rol() || 'Sin rol' }}</div>
      </div>
      <div class="user">
        <div class="avatar">{{ initials() }}</div>
      </div>
    </header>
  `,
  styles: [
    `
      .topbar {
        height: var(--header-height);
        background: var(--color-surface);
        border-bottom: 1px solid var(--color-border);
        display: flex;
        align-items: center;
        justify-content: space-between;
        padding: 0 24px;
        position: sticky;
        top: 0;
        z-index: 10;
      }
      .hello { font-weight: 600; }
      .role { font-size: 12px; color: var(--color-text-soft); }
      .avatar {
        width: 38px; height: 38px; border-radius: 50%;
        background: var(--color-primary-soft); color: var(--color-primary);
        display: grid; place-items: center; font-weight: 700;
      }
    `,
  ],
})
export class HeaderComponent {
  auth = inject(AuthService);

  initials(): string {
    const u = this.auth.currentUser();
    if (!u) return '?';
    const parts = u.nombre_completo.split(' ').filter(Boolean);
    return ((parts[0]?.[0] ?? '') + (parts[1]?.[0] ?? '')).toUpperCase();
  }
}
