import { Component, inject, signal } from '@angular/core';
import { HttpClient, HttpErrorResponse } from '@angular/common/http';
import { FormsModule } from '@angular/forms';

const API = 'http://127.0.0.1:8000';

interface Message { question: string; answer: string; pages: number[]; }

@Component({
  selector: 'app-root',
  imports: [FormsModule],
  template: `
    <main style="max-width:700px;margin:2rem auto;font-family:sans-serif">
      <h1>Docbot</h1>

      <input type="file" accept=".pdf" (change)="upload($event)" [disabled]="busy()" />
      <p>{{ status() }}</p>

      @for (m of messages(); track $index) {
        <p><b>You:</b> {{ m.question }}</p>
        <p style="white-space:pre-wrap"><b>Bot:</b> {{ m.answer }}</p>
        <small>Pages searched: {{ m.pages.join(', ') }}</small>
      }

      <form (ngSubmit)="ask()">
        <input name="q" [(ngModel)]="question" placeholder="Ask about the document" style="width:75%" />
        <button [disabled]="busy()">Ask</button>
      </form>
    </main>
  `,
})
export class App {
  private http = inject(HttpClient);
  question = '';
  messages = signal<Message[]>([]);
  status = signal('');
  busy = signal(false);

  upload(event: Event) {
    const file = (event.target as HTMLInputElement).files?.[0];
    if (!file) return;
    const form = new FormData();
    form.append('file', file);   // must match the FastAPI parameter name
    this.start('Indexing document...');
    this.http.post<{ chunks: number }>(`${API}/upload`, form).subscribe({
      next: r => this.done(`Ready: ${r.chunks} chunks indexed`),
      error: e => this.fail(e),
    });
  }

  ask() {
    const question = this.question.trim();
    if (!question || this.busy()) return;
    this.start('Thinking...');
    this.http.post<{ answer: string; pages: number[] }>(`${API}/ask`, { question }).subscribe({
      next: r => {
        this.messages.update(list => [...list, { question, ...r }]);
        this.question = '';
        this.done('');
      },
      error: e => this.fail(e),
    });
  }

  private start(text: string) { this.busy.set(true); this.status.set(text); }
  private done(text: string) { this.busy.set(false); this.status.set(text); }
  private fail(e: HttpErrorResponse) {
    this.done(e.error?.detail ?? 'Request failed. Is the API running?');
  }
}