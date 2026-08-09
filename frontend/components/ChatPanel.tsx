"use client";

import { useState } from "react";
import { askQuestion, type AskResponse } from "@/lib/api";

interface Turn {
  question: string;
  response?: AskResponse;
  loading: boolean;
}

export default function ChatPanel() {
  const [question, setQuestion] = useState("");
  const [turns, setTurns] = useState<Turn[]>([]);

  async function handleSubmit(e: React.FormEvent) {
    e.preventDefault();
    const q = question.trim();
    if (!q) return;

    setQuestion("");
    setTurns((prev) => [...prev, { question: q, loading: true }]);

    try {
      const response = await askQuestion(q);
      setTurns((prev) =>
        prev.map((turn, i) =>
          i === prev.length - 1 ? { ...turn, response, loading: false } : turn
        )
      );
    } catch {
      setTurns((prev) =>
        prev.map((turn, i) =>
          i === prev.length - 1
            ? {
                ...turn,
                loading: false,
                response: { answer: "Something went wrong. Please try again.", sources: [] },
              }
            : turn
        )
      );
    }
  }

  return (
    <div className="flex flex-col gap-4">
      <div className="flex flex-col gap-6">
        {turns.map((turn, i) => (
          <div key={i} className="flex flex-col gap-2">
            <div className="self-end rounded-lg bg-blue-600 text-white px-4 py-2 max-w-lg">
              {turn.question}
            </div>
            <div className="self-start rounded-lg bg-gray-100 dark:bg-gray-800 px-4 py-2 max-w-lg">
              {turn.loading ? (
                <span className="text-gray-400">Thinking…</span>
              ) : (
                <div>
                  <p className="whitespace-pre-wrap">{turn.response?.answer}</p>
                  {turn.response && turn.response.sources.length > 0 && (
                    <div className="mt-3 border-t border-gray-300 dark:border-gray-700 pt-2 text-xs text-gray-500">
                      <p className="font-medium mb-1">Sources</p>
                      {turn.response.sources.map((s, j) => (
                        <p key={j} className="mb-1">
                          <span className="font-medium">{s.document}:</span>{" "}
                          {s.excerpt}…
                        </p>
                      ))}
                    </div>
                  )}
                </div>
              )}
            </div>
          </div>
        ))}
      </div>

      <form onSubmit={handleSubmit} className="flex gap-2">
        <input
          className="flex-1 rounded-lg border border-gray-300 dark:border-gray-700 bg-transparent px-4 py-2"
          placeholder="Ask a question about your documents…"
          value={question}
          onChange={(e) => setQuestion(e.target.value)}
        />
        <button
          type="submit"
          className="rounded-lg bg-black text-white dark:bg-white dark:text-black px-4 py-2 font-medium"
        >
          Ask
        </button>
      </form>
    </div>
  );
}
