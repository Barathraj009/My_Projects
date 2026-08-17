import { useState } from "react";
import { useNavigate } from "react-router-dom";
import EmailInput from "../components/EmailInput";
import ErrorState from "../components/ErrorState";
import { api, extractErrorMessage } from "../services/api";

export default function Analyze() {
  const navigate = useNavigate();
  const [subject, setSubject] = useState("");
  const [body, setBody] = useState("");
  const [loading, setLoading] = useState(false);
  const [validationMessage, setValidationMessage] = useState<string | null>(null);
  const [errorMessage, setErrorMessage] = useState<string | null>(null);

  const handleClear = () => {
    setSubject("");
    setBody("");
    setValidationMessage(null);
    setErrorMessage(null);
  };

  const handleLoadExample = (example: { subject: string; body: string }) => {
    setSubject(example.subject);
    setBody(example.body);
    setValidationMessage(null);
    setErrorMessage(null);
  };

  const handleAnalyze = async () => {
    setErrorMessage(null);

    if (!subject.trim() && !body.trim()) {
      setValidationMessage("Please enter a subject or email body before analyzing.");
      return;
    }
    if (body.length > 20000) {
      setValidationMessage("Email body is too long. Please keep it under 20,000 characters.");
      return;
    }
    setValidationMessage(null);
    setLoading(true);

    try {
      const result = await api.analyze({ subject, body });
      navigate("/results", { state: { result, subject, body } });
    } catch (err) {
      setErrorMessage(extractErrorMessage(err));
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="mx-auto max-w-3xl px-4 py-10 sm:px-6 sm:py-14">
      <h1 className="font-display text-3xl font-bold tracking-tight text-ink-900">Analyze an email</h1>
      <p className="mt-2 font-body text-ink-500">
        Paste in a subject and body. Content is processed locally by this app's own backend —
        it is not sent to any third-party AI service.
      </p>

      <div className="mt-8">
        {errorMessage && (
          <div className="mb-5">
            <ErrorState message={errorMessage} />
          </div>
        )}
        <EmailInput
          subject={subject}
          body={body}
          onSubjectChange={setSubject}
          onBodyChange={setBody}
          onAnalyze={handleAnalyze}
          onClear={handleClear}
          onLoadExample={handleLoadExample}
          loading={loading}
          validationMessage={validationMessage}
        />
      </div>
    </div>
  );
}
