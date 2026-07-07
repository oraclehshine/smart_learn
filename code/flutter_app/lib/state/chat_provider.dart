import 'dart:async';
import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:uuid/uuid.dart';
import '../models/message.dart';
import '../models/conversation.dart';
import '../services/ai_service.dart';
import 'process_provider.dart';

class ChatState {
  final List<Conversation> conversations;
  final String? activeConversationId;
  final List<Message> messages;
  final bool isStreaming;
  final String streamingBuffer;
  final String? error;

  const ChatState({
    this.conversations = const [],
    this.activeConversationId,
    this.messages = const [],
    this.isStreaming = false,
    this.streamingBuffer = '',
    this.error,
  });

  ChatState copyWith({
    List<Conversation>? conversations,
    String? activeConversationId,
    List<Message>? messages,
    bool? isStreaming,
    String? streamingBuffer,
    String? error,
    bool clearError = false,
  }) {
    return ChatState(
      conversations: conversations ?? this.conversations,
      activeConversationId: activeConversationId ?? this.activeConversationId,
      messages: messages ?? this.messages,
      isStreaming: isStreaming ?? this.isStreaming,
      streamingBuffer: streamingBuffer ?? this.streamingBuffer,
      error: clearError ? null : (error ?? this.error),
    );
  }
}

class ChatNotifier extends StateNotifier<ChatState> {
  final AIService _aiService;
  final _uuid = const Uuid();

  ChatNotifier(this._aiService) : super(const ChatState());

  /// Create a new conversation.
  void createNewConversation() {
    final conv = Conversation(
      id: _uuid.v4(),
      title: '新对话',
      createdAt: DateTime.now(),
      updatedAt: DateTime.now(),
    );
    state = state.copyWith(
      conversations: [conv, ...state.conversations],
      activeConversationId: conv.id,
      messages: [],
      streamingBuffer: '',
    );
  }

  /// Switch to an existing conversation.
  void switchConversation(String conversationId) {
    state = state.copyWith(
      activeConversationId: conversationId,
      messages: [], // TODO: load from SQLite
      streamingBuffer: '',
    );
  }

  /// Send a user message and start SSE streaming.
  Future<void> sendMessage(String content, {Map<String, dynamic>? extra}) async {
    if (content.trim().isEmpty || state.isStreaming) return;

    // Ensure we have an active conversation
    String convId = state.activeConversationId ?? '';
    if (convId.isEmpty) {
      final conv = Conversation(
        id: _uuid.v4(),
        title: content.length > 30 ? '${content.substring(0, 30)}...' : content,
        createdAt: DateTime.now(),
        updatedAt: DateTime.now(),
      );
      convId = conv.id;
      state = state.copyWith(
        conversations: [conv, ...state.conversations],
        activeConversationId: convId,
      );
    }

    final userMsg = Message(
      id: _uuid.v4(),
      conversationId: convId,
      role: MessageRole.user,
      content: content,
      timestamp: DateTime.now(),
    );

    state = state.copyWith(
      messages: [...state.messages, userMsg],
      isStreaming: true,
      streamingBuffer: '',
    );

    final assistantId = _uuid.v4();
    final buffer = StringBuffer();

    try {
      final stream = _aiService.postQuery(content, extra: extra);
      await for (final event in stream) {
        if (event.type == 'error') {
          state = state.copyWith(error: event.error);
        } else if (event.token != null) {
          buffer.write(event.token);
          state = state.copyWith(streamingBuffer: buffer.toString());
        }
      }
    } catch (e) {
      state = state.copyWith(error: e.toString());
    }

    // Finalize the assistant message
    if (buffer.isNotEmpty || state.streamingBuffer.isNotEmpty) {
      final finalContent = buffer.isNotEmpty ? buffer.toString() : state.streamingBuffer;
      final assistantMsg = Message(
        id: assistantId,
        conversationId: convId,
        role: MessageRole.assistant,
        content: finalContent,
        timestamp: DateTime.now(),
      );
      state = state.copyWith(
        messages: [...state.messages, assistantMsg],
        isStreaming: false,
        streamingBuffer: '',
      );
      // Update conversation title and timestamp
      _updateConversationMeta(convId, content, finalContent);
    } else {
      state = state.copyWith(isStreaming: false, streamingBuffer: '');
    }
  }

  void _updateConversationMeta(String convId, String userMsg, String assistantMsg) {
    final updated = state.conversations.map((c) {
      if (c.id == convId) {
        return c.copyWith(
          title: userMsg.length > 30 ? '${userMsg.substring(0, 30)}...' : userMsg,
          updatedAt: DateTime.now(),
          messageCount: c.messageCount + 2,
          lastMessagePreview: assistantMsg.length > 50
              ? '${assistantMsg.substring(0, 50)}...'
              : assistantMsg,
        );
      }
      return c;
    }).toList();
    state = state.copyWith(conversations: updated);
  }

  /// Delete a conversation.
  void deleteConversation(String id) {
    final updated = state.conversations.where((c) => c.id != id).toList();
    if (state.activeConversationId == id) {
      state = state.copyWith(
        conversations: updated,
        activeConversationId: updated.isEmpty ? null : updated.first.id,
        messages: [],
      );
    } else {
      state = state.copyWith(conversations: updated);
    }
  }

  void clearError() {
    state = state.copyWith(clearError: true);
  }
}

final chatProvider = StateNotifierProvider<ChatNotifier, ChatState>((ref) {
  return ChatNotifier(ref.read(aiServiceProvider));
});
