import 'package:flutter/material.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';
import '../../state/chat_provider.dart';
import '../../models/message.dart';
import '../../models/approval_request.dart';
import '../../state/approval_provider.dart';
import 'widgets/conversation_list.dart';
import 'widgets/message_bubble.dart';
import 'widgets/chat_input_bar.dart';
import 'widgets/approval_card.dart';

class ChatScreen extends ConsumerStatefulWidget {
  final String? conversationId;
  final String? initialQuery;
  final Map<String, dynamic>? extraContext;

  const ChatScreen({
    super.key,
    this.conversationId,
    this.initialQuery,
    this.extraContext,
  });

  @override
  ConsumerState<ChatScreen> createState() => _ChatScreenState();
}

class _ChatScreenState extends ConsumerState<ChatScreen> {
  final _scrollController = ScrollController();
  final _inputController = TextEditingController();

  @override
  void initState() {
    super.initState();
    WidgetsBinding.instance.addPostFrameCallback((_) {
      if (widget.initialQuery != null && widget.initialQuery!.isNotEmpty) {
        ref.read(chatProvider.notifier).sendMessage(
              widget.initialQuery!,
              extra: widget.extraContext,
            );
      }
    });
  }

  @override
  void dispose() {
    _scrollController.dispose();
    _inputController.dispose();
    super.dispose();
  }

  void _scrollToBottom() {
    WidgetsBinding.instance.addPostFrameCallback((_) {
      if (_scrollController.hasClients) {
        _scrollController.animateTo(
          _scrollController.position.maxScrollExtent,
          duration: const Duration(milliseconds: 200),
          curve: Curves.easeOut,
        );
      }
    });
  }

  void _handleDelete() {
    final state = ref.read(chatProvider);
    if (state.activeConversationId == null) return;
    showDialog(
      context: context,
      builder: (ctx) => AlertDialog(
        title: const Text('确认删除对话？'),
        content: Text('此操作不可撤销'),
        actions: [
          TextButton(onPressed: () => Navigator.pop(ctx), child: const Text('取消')),
          FilledButton(
            onPressed: () {
              ref.read(chatProvider.notifier).deleteConversation(state.activeConversationId!);
              Navigator.pop(ctx);
            },
            style: FilledButton.styleFrom(backgroundColor: const Color(0xFFE17055)),
            child: const Text('确认删除'),
          ),
        ],
      ),
    );
  }

  @override
  Widget build(BuildContext context) {
    final state = ref.watch(chatProvider);

    return Row(
      children: [
        // Conversation list panel
        SizedBox(
          width: 280,
          child: ConversationListPanel(
            conversations: state.conversations,
            activeId: state.activeConversationId,
            onSelect: (conv) => ref.read(chatProvider.notifier).switchConversation(conv.id),
            onDelete: (conv) => ref.read(chatProvider.notifier).deleteConversation(conv.id),
            onNew: () => ref.read(chatProvider.notifier).createNewConversation(),
          ),
        ),
        const VerticalDivider(width: 1),
        // Chat area
        Expanded(
          child: Column(
            children: [
              _buildToolbar(context, state),
              const Divider(height: 1),
              Expanded(
                child: state.messages.isEmpty && !state.isStreaming
                    ? _buildEmptyState(context)
                    : _buildMessageList(context, state),
              ),
              ChatInputBar(
                controller: _inputController,
                isStreaming: state.isStreaming,
                onSubmit: (text) {
                  ref.read(chatProvider.notifier).sendMessage(text);
                  _scrollToBottom();
                },
              ),
            ],
          ),
        ),
      ],
    );
  }

  Widget _buildToolbar(BuildContext context, ChatState state) {
    final convTitle = state.conversations
        .where((c) => c.id == state.activeConversationId)
        .map((c) => c.title)
        .firstOrNull;

    return Container(
      height: 56,
      padding: const EdgeInsets.symmetric(horizontal: 16),
      decoration: BoxDecoration(
        color: Theme.of(context).colorScheme.surface.withAlpha(180),
        border: Border(
          bottom: BorderSide(
            color: Theme.of(context).dividerColor.withAlpha(50),
          ),
        ),
      ),
      child: Row(
        children: [
          Icon(Icons.chat_bubble_outline, size: 20, color: Theme.of(context).colorScheme.primary),
          const SizedBox(width: 8),
          Text(
            convTitle ?? '新对话',
            style: Theme.of(context).textTheme.titleSmall?.copyWith(fontWeight: FontWeight.w600),
          ),
          const Spacer(),
          IconButton(
            icon: const Icon(Icons.save_outlined, size: 20),
            tooltip: '保存对话 (Ctrl+S)',
            onPressed: () {
              ScaffoldMessenger.of(context).showSnackBar(
                const SnackBar(content: Text('已保存'), duration: Duration(seconds: 1)),
              );
            },
          ),
          IconButton(
            icon: const Icon(Icons.delete_outline, size: 20),
            tooltip: '删除对话 (Ctrl+D)',
            onPressed: _handleDelete,
          ),
          IconButton(
            icon: const Icon(Icons.fullscreen_outlined, size: 20),
            tooltip: '全屏 (F11)',
            onPressed: () {},
          ),
        ],
      ),
    );
  }

  Widget _buildEmptyState(BuildContext context) {
    return Center(
      child: Padding(
        padding: const EdgeInsets.all(32),
        child: Column(
          mainAxisAlignment: MainAxisAlignment.center,
          children: [
            Container(
              width: 72,
              height: 72,
              decoration: BoxDecoration(
                gradient: const LinearGradient(
                  colors: [Color(0xFF6C5CE7), Color(0xFFA29BFE)],
                ),
                borderRadius: BorderRadius.circular(20),
              ),
              child: const Icon(Icons.school, size: 32, color: Colors.white),
            ),
            const SizedBox(height: 20),
            Text(
              'Smart Learn',
              style: Theme.of(context).textTheme.headlineSmall?.copyWith(
                    fontWeight: FontWeight.w700,
                    color: const Color(0xFF6C5CE7),
                  ),
            ),
            const SizedBox(height: 6),
            Text(
              'AI 数学教学助手',
              style: Theme.of(context).textTheme.bodyLarge?.copyWith(
                    color: Theme.of(context).colorScheme.onSurface.withAlpha(150),
                  ),
            ),
            const SizedBox(height: 28),
            _buildSuggestionChips(context),
          ],
        ),
      ),
    );
  }

  Widget _buildSuggestionChips(BuildContext context) {
    final suggestions = ['不等式有几种形式', '什么是二次函数', '生成一份教案', '帮我分析这道题'];
    return Wrap(
      spacing: 8,
      runSpacing: 8,
      alignment: WrapAlignment.center,
      children: suggestions.map((s) {
        return ActionChip(
          label: Text(s),
          onPressed: () {
            ref.read(chatProvider.notifier).sendMessage(s);
            _scrollToBottom();
          },
          backgroundColor: Theme.of(context).colorScheme.surfaceContainerHighest.withAlpha(100),
          side: BorderSide(
            color: Theme.of(context).colorScheme.outline.withAlpha(40),
          ),
          shape: RoundedRectangleBorder(borderRadius: BorderRadius.circular(14)),
        );
      }).toList(),
    );
  }

  Widget _buildMessageList(BuildContext context, ChatState state) {
    return GestureDetector(
      onTap: () {
        // Dismiss any open context menus
      },
      child: ListView.builder(
        controller: _scrollController,
        padding: const EdgeInsets.symmetric(vertical: 16),
        itemCount: state.messages.length + (state.isStreaming ? 1 : 0),
        itemBuilder: (context, index) {
          if (index < state.messages.length) {
            final msg = state.messages[index];
            // Check if this message has an approval event in metadata
            final approvalData = msg.metadata?['approval'];
            if (approvalData != null) {
              return _buildApprovalInline(msg, approvalData as Map<String, dynamic>);
            }
            return MessageBubble(message: msg);
          }
          return MessageBubble(
            message: Message(
              id: 'streaming',
              conversationId: '',
              role: MessageRole.assistant,
              content: state.streamingBuffer,
              timestamp: DateTime.now(),
            ),
            isStreaming: true,
          );
        },
      ),
    );
  }

  Widget _buildApprovalInline(Message msg, Map<String, dynamic> data) {
    final request = ApprovalRequest.fromEvent(data['id'] as String? ?? '', data);
    final state = ref.watch(approvalProvider);
    final current = state.history[request.id] ?? state.pending
        .where((r) => r.id == request.id)
        .firstOrNull ?? request;

    return Column(
      children: [
        if (msg.content.isNotEmpty) MessageBubble(message: msg),
        Padding(
          padding: const EdgeInsets.symmetric(horizontal: 48),
          child: ApprovalCard(request: current),
        ),
      ],
    );
  }
}
