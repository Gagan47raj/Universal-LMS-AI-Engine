/**
 * Message Component
 * Displays a single chat message with role-based styling
 */
import React from 'react';
import type { ChatMessage } from '../types/api';

interface MessageProps {
  message: ChatMessage;
}

export function Message({ message }: MessageProps) {
  const isUser = message.role === 'user';
  const isError = message.role === 'assistant' && message.content.startsWith('⚠️ Error:');

  const formatTime = (date: Date) => {
    return date.toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' });
  };

  const renderContent = () => {
    // Handle code blocks and inline code
    const parts = message.content.split(/(`[^`]+`)|(\n```[\s\S]*?```\n)/g);
    return parts.map((part, index) => {
      if (part.startsWith('```') && part.endsWith('```')) {
        const code = part.replace(/^```\w*\n/, '').replace(/\n```$/, '');
        return (
          <pre key={index} className="bg-gray-900 text-gray-100 p-3 rounded-lg overflow-x-auto mt-2">
            <code className="text-sm">{code}</code>
          </pre>
        );
      }
      if (part.startsWith('`') && part.endsWith('`')) {
        return (
          <code key={index} className="bg-gray-100 dark:bg-gray-800 px-1.5 py-0.5 rounded text-sm font-mono">
            {part.slice(1, -1)}
          </code>
        );
      }
      // Split by newlines for regular text
      return part.split('\n').map((line, i) => (
        <React.Fragment key={i}>
          {line}
          {i < part.split('\n').length - 1 && <br />}
        </React.Fragment>
      ));
    });
  };

  const bubbleClass = isUser
    ? 'chat-message-bubble chat-message-user'
    : isError
    ? 'chat-message-bubble chat-message-error'
    : 'chat-message-bubble chat-message-assistant';

  const avatarClass = isUser
    ? 'chat-avatar chat-avatar-user'
    : 'chat-avatar chat-avatar-ai';

  const avatarText = isUser ? 'You' : 'AI';

  const metaClass = `flex items-center gap-2 mt-1 text-xs text-gray-500 dark:text-gray-400 ${isUser ? 'justify-end' : 'justify-start'}`;

  return (
    <div className={`flex gap-3 ${isUser ? 'flex-row-reverse' : 'flex-row'} animate-fade-in`}>
      {!isUser && (
        <div className={avatarClass}>
          {avatarText}
        </div>
      )}
      <div className={`max-w-[75%] ${isUser ? 'text-right' : 'text-left'}`}>
        <div className={bubbleClass}>
          <div className="whitespace-pre-wrap">{renderContent()}</div>
        </div>
        <div className={metaClass}>
          <span>{formatTime(message.timestamp)}</span>
          {message.model && !isUser && (
            <span className="px-1.5 py-0.5 bg-gray-200 dark:bg-gray-700 rounded text-[10px]">
              {message.model}
            </span>
          )}
          {message.usage && !isUser && (
            <span className="px-1.5 py-0.5 bg-gray-200 dark:bg-gray-700 rounded text-[10px]">
              {message.usage.total_tokens} tokens
            </span>
          )}
        </div>
      </div>
      {isUser && (
        <div className={avatarClass}>
          {avatarText}
        </div>
      )}
    </div>
  );
}