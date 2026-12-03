/**
 * Message Input Component
 * Textarea with send button, keyboard shortcuts, and validation
 */
import { useRef, useState } from 'react';
import type { KeyboardEvent, FormEvent } from 'react';

interface MessageInputProps {
  onSend: (message: string) => void;
  disabled?: boolean;
  placeholder?: string;
}

export function MessageInput({ onSend, disabled = false, placeholder = 'Type a message...' }: MessageInputProps) {
  const [value, setValue] = useState('');
  const [rows, setRows] = useState(1);
  const textareaRef = useRef<HTMLTextAreaElement>(null);

  const MAX_ROWS = 8;
  const MAX_LENGTH = 8000;

  const handleChange = (e: React.ChangeEvent<HTMLTextAreaElement>) => {
    const newValue = e.target.value;
    if (newValue.length <= MAX_LENGTH) {
      setValue(newValue);
      // Auto-resize textarea
      const lineCount = newValue.split('\n').length;
      setRows(Math.min(lineCount, MAX_ROWS));
    }
  };

  const handleKeyDown = (e: KeyboardEvent<HTMLTextAreaElement>) => {
    if (e.key === 'Enter' && !e.shiftKey) {
      e.preventDefault();
      handleSubmit();
    }
  };

  const handleSubmit = () => {
    const trimmed = value.trim();
    if (trimmed && !disabled) {
      onSend(trimmed);
      setValue('');
      setRows(1);
      textareaRef.current?.focus();
    }
  };

  const handlePaste = (e: React.ClipboardEvent<HTMLTextAreaElement>) => {
    const pastedText = e.clipboardData.getData('text');
    const currentLength = value.length;
    if (currentLength + pastedText.length > MAX_LENGTH) {
      e.preventDefault();
      const allowedText = pastedText.slice(0, MAX_LENGTH - currentLength);
      document.execCommand('insertText', false, allowedText);
    }
  };

  const charCount = value.length;
  const isNearLimit = charCount > MAX_LENGTH * 0.9;

  return (
    <form onSubmit={(e: FormEvent) => { e.preventDefault(); handleSubmit(); }} className="w-full">
      <div className="relative">
        <textarea
          ref={textareaRef}
          value={value}
          onChange={handleChange}
          onKeyDown={handleKeyDown}
          onPaste={handlePaste}
          disabled={disabled}
          placeholder={placeholder}
          rows={rows}
          maxLength={MAX_LENGTH}
          className="input-textarea"
          style={{ minHeight: '48px' }}
          aria-label="Chat message input"
        />
        <div className="absolute bottom-2 right-2 flex items-center gap-2">
          <span className={`text-xs ${isNearLimit ? 'text-yellow-500' : 'text-gray-400'} dark:text-gray-500`}>
            {charCount}/{MAX_LENGTH}
          </span>
          <button
            type="submit"
            disabled={disabled || !value.trim()}
            onClick={handleSubmit}
            className="btn-primary p-2"
            aria-label="Send message"
            title="Send (Enter) / New line (Shift+Enter)"
          >
            <svg className="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
              <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M12 19l9 2-9-18-9 18 9-2zm0 0v-8" />
            </svg>
          </button>
        </div>
      </div>
      <div className="flex items-center justify-between mt-2 text-xs text-gray-500 dark:text-gray-400">
        <span>Press <kbd className="px-1.5 py-0.5 bg-gray-100 dark:bg-gray-800 rounded text-gray-700 dark:text-gray-300">Enter</kbd> to send, <kbd className="px-1.5 py-0.5 bg-gray-100 dark:bg-gray-800 rounded text-gray-700 dark:text-gray-300">Shift+Enter</kbd> for new line</span>
        {disabled && <span className="text-yellow-500">AI is responding...</span>}
      </div>
    </form>
  );
}