"use client";

import { useState, useRef } from "react";
import { useRouter } from "next/navigation";

interface InterviewForm {
  subjectType: "grandparent" | "elder" | "migration" | "business" | "tradition";
  subjectName: string;
  subjectRelation: string;
  questions: { q: string; a: string }[];
  notes: string;
  voiceRecording?: string;
  photoAttachments: string[];
}

const INTERVIEW_TEMPLATES: Record<string, { title: string; questions: string[] }> = {
  grandparent: {
    title: "Grandparent Interview",
    questions: [
      "Where were you born and what was your childhood like?",
      "What are your earliest memories of our family?",
      "How did you meet your spouse?",
      "What traditions did your parents pass down to you?",
      "What was the most significant change you witnessed in your lifetime?",
      "What do you want future generations to remember about you?",
      "What family recipes do you remember from your childhood?",
      "Where did our ancestors originally come from?",
    ],
  },
  migration: {
    title: "Migration Story Interview",
    questions: [
      "Where did you migrate from and why?",
      "What year did the migration happen?",
      "Who came with you on the journey?",
      "What did you bring with you?",
      "What was the hardest part of the journey?",
      "How did you choose your new home?",
      "What did you leave behind?",
      "How did the migration change our family?",
    ],
  },
  business: {
    title: "Family Business History",
    questions: [
      "What business did our family start?",
      "Who founded it and in what year?",
      "What inspired the business?",
      "How has it changed over generations?",
      "What are the key lessons learned?",
      "What traditions from the business still continue?",
    ],
  },
  tradition: {
    title: "Tradition Documentation",
    questions: [
      "What festival or tradition are we discussing?",
      "How was it celebrated in your childhood?",
      "What is the significance behind it?",
      "What special foods are prepared?",
      "Who in the family traditionally leads the celebration?",
      "How has the celebration changed over time?",
    ],
  },
};

export function ElderInterviewToolkit() {
  const router = useRouter();
  const [form, setForm] = useState<InterviewForm>({
    subjectType: "grandparent",
    subjectName: "",
    subjectRelation: "",
    questions: [],
    notes: "",
    photoAttachments: [],
  });
  const [step, setStep] = useState(0);
  const [currentAnswers, setCurrentAnswers] = useState<string[]>([]);
  const fileRef = useRef<HTMLInputElement>(null);

  const template = INTERVIEW_TEMPLATES[form.subjectType];

  const startInterview = () => {
    setForm((f) => ({ ...f, questions: template.questions.map((q) => ({ q, a: "" })) }));
    setCurrentAnswers(new Array(template.questions.length).fill(""));
    setStep(2);
  };

  const handleAnswer = (idx: number, value: string) => {
    const next = [...currentAnswers];
    next[idx] = value;
    setCurrentAnswers(next);
  };

  const handleSave = () => {
    const { offlineDraftsManager } = require("../../lib/offline-drafts");
    const updatedQuestions = form.questions.map((item, i) => ({ ...item, a: currentAnswers[i] }));
    offlineDraftsManager.saveLocalDraft(`interview_${Date.now()}`, {
      type: "interview",
      ...form,
      questions: updatedQuestions,
      template: form.subjectType,
      completed_at: new Date().toISOString(),
    });
    router.push("/feed");
  };

  return (
    <div className="max-w-2xl mx-auto px-4 py-6">
      <h1 className="text-2xl font-bold font-display text-text mb-1">Elder Interview Toolkit</h1>
      <p className="text-sm text-text-secondary mb-6">Preserve family knowledge through guided interviews</p>

      {step === 0 && (
        <div className="space-y-4">
          <p className="text-sm text-text-secondary">Select the type of interview:</p>
          <div className="grid grid-cols-2 gap-3">
            {Object.entries(INTERVIEW_TEMPLATES).map(([key, t]) => (
              <button key={key} onClick={() => { setForm((f) => ({ ...f, subjectType: key as InterviewForm["subjectType"] })); setStep(1); }}
                className="bg-bg-card border border-border rounded-xl p-4 text-left hover:border-primary transition-colors"
              >
                <h3 className="font-bold text-text text-sm">{t.title}</h3>
                <p className="text-[10px] text-text-muted mt-1">{t.questions.length} questions</p>
              </button>
            ))}
          </div>
        </div>
      )}

      {step === 1 && (
        <div className="space-y-4">
          <h2 className="font-bold text-text">{INTERVIEW_TEMPLATES[form.subjectType].title}</h2>
          <div className="space-y-3">
            <div>
              <label className="text-xs text-text-secondary block mb-1">Subject Name</label>
              <input type="text" value={form.subjectName} onChange={(e) => setForm((f) => ({ ...f, subjectName: e.target.value }))}
                className="w-full bg-bg-card text-text rounded-lg px-3 py-2 border border-border text-sm focus:outline-none focus:border-primary" placeholder="e.g., Grandfather Ramesh" />
            </div>
            <div>
              <label className="text-xs text-text-secondary block mb-1">Relationship to you</label>
              <input type="text" value={form.subjectRelation} onChange={(e) => setForm((f) => ({ ...f, subjectRelation: e.target.value }))}
                className="w-full bg-bg-card text-text rounded-lg px-3 py-2 border border-border text-sm focus:outline-none focus:border-primary" placeholder="e.g., Maternal Grandfather" />
            </div>
            <button onClick={startInterview}
              disabled={!form.subjectName}
              className="w-full bg-primary text-white py-3 rounded-xl font-bold text-sm disabled:opacity-40"
            >Start Interview</button>
          </div>
        </div>
      )}

      {step === 2 && (
        <div className="space-y-4">
          <div className="flex items-center justify-between">
            <h2 className="font-bold text-text text-sm">Interviewing {form.subjectName}</h2>
            <span className="text-xs text-text-muted">{currentAnswers.filter((a) => a.trim()).length}/{template.questions.length} answered</span>
          </div>
          <div className="space-y-4">
            {template.questions.map((q, i) => (
              <div key={i} className="bg-bg-card border border-border rounded-xl p-4">
                <p className="text-sm font-bold text-text mb-2">{i + 1}. {q}</p>
                <textarea value={currentAnswers[i]} onChange={(e) => handleAnswer(i, e.target.value)}
                  className="w-full bg-bg text-text rounded-lg p-3 text-sm border border-border focus:outline-none focus:border-primary resize-none h-20"
                  placeholder="Record their answer..." />
              </div>
            ))}
          </div>
          <button onClick={handleSave}
            disabled={currentAnswers.filter((a) => a.trim()).length === 0}
            className="w-full bg-primary text-white py-3 rounded-xl font-bold text-sm disabled:opacity-40"
          >Save Interview</button>
        </div>
      )}
    </div>
  );
}
