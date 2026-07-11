import { render, screen } from '@testing-library/react';
import userEvent from '@testing-library/user-event';
import ChatPanel from '../ChatPanel';
import { vi } from 'vitest';

describe('ChatPanel', () => {
  it('renders empty state when no messages', () => {
    render(<ChatPanel messages={[]} isLoading={false} onSendMessage={vi.fn()} />);
    
    expect(screen.getByText('How can I help you today?')).toBeInTheDocument();
  });

  it('calls onSendMessage when clicking send', async () => {
    const user = userEvent.setup();
    const mockOnSendMessage = vi.fn();
    
    render(<ChatPanel messages={[]} isLoading={false} onSendMessage={mockOnSendMessage} />);
    
    const input = screen.getByPlaceholderText('Describe your interaction...');
    await user.type(input, 'Test message');
    
    const sendButton = screen.getByRole('button', { name: /send message/i });
    await user.click(sendButton);
    
    expect(mockOnSendMessage).toHaveBeenCalledWith('Test message');
  });

  it('shows loading indicator when isLoading is true', () => {
    render(<ChatPanel messages={[]} isLoading={true} onSendMessage={vi.fn()} />);
    
    expect(screen.getByText('Thinking...')).toBeInTheDocument();
    
    const input = screen.getByPlaceholderText('Describe your interaction...');
    expect(input).toBeDisabled();
  });

  it('renders messages and tool badges', () => {
    const messages = [
      { id: '1', role: 'user', content: 'Met doctor' },
      { id: '2', role: 'agent', content: 'Updated form', toolsCalled: ['log_interaction'] }
    ];
    
    render(<ChatPanel messages={messages} isLoading={false} onSendMessage={vi.fn()} />);
    
    expect(screen.getByText('Met doctor')).toBeInTheDocument();
    expect(screen.getByText('Updated form')).toBeInTheDocument();
    expect(screen.getByText('🛠 log_interaction')).toBeInTheDocument();
  });
});
