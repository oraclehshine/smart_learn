import 'package:flutter/material.dart';
import 'package:flutter_markdown/flutter_markdown.dart';
import '../../../../models/message.dart';
import '../../../../theme/app_theme.dart';

class MessageBubble extends StatelessWidget {
  final Message message;
  final bool isStreaming;

  const MessageBubble({
    super.key,
    required this.message,
    this.isStreaming = false,
  });

  @override
  Widget build(BuildContext context) {
    final isUser = message.role == MessageRole.user;
    final isDark = Theme.of(context).brightness == Brightness.dark;

    return Padding(
      padding: const EdgeInsets.symmetric(horizontal: 16, vertical: 6),
      child: Row(
        mainAxisAlignment: isUser ? MainAxisAlignment.end : MainAxisAlignment.start,
        crossAxisAlignment: CrossAxisAlignment.start,
        children: [
          if (!isUser) ...[
            _buildAvatar(context),
            const SizedBox(width: 10),
          ],
          Flexible(
            child: Container(
              constraints: BoxConstraints(
                maxWidth: MediaQuery.of(context).size.width * 0.75,
              ),
              padding: const EdgeInsets.symmetric(horizontal: 16, vertical: 12),
              decoration: BoxDecoration(
                color: isUser
                    ? AppColors.primary.withAlpha(isDark ? 200 : 230)
                    : (isDark
                        ? Colors.white.withAlpha(20)
                        : Colors.white.withAlpha(220)),
                borderRadius: BorderRadius.only(
                  topLeft: const Radius.circular(16),
                  topRight: const Radius.circular(16),
                  bottomLeft: isUser
                      ? const Radius.circular(16)
                      : const Radius.circular(4),
                  bottomRight: isUser
                      ? const Radius.circular(4)
                      : const Radius.circular(16),
                ),
                border: Border.all(
                  color: isUser
                      ? AppColors.primary.withAlpha(40)
                      : (isDark ? Colors.white.withAlpha(15) : Colors.black.withAlpha(10)),
                  width: 1,
                ),
                boxShadow: [
                  BoxShadow(
                    color: (isUser ? AppColors.primary : Colors.black).withAlpha(isDark ? 20 : 8),
                    blurRadius: 8,
                    offset: const Offset(0, 2),
                  ),
                ],
              ),
              child: isUser
                  ? _buildUserContent(context, isDark)
                  : _buildAssistantContent(context, isDark),
            ),
          ),
          if (isUser) ...[
            const SizedBox(width: 10),
            _buildAvatar(context),
          ],
        ],
      ),
    );
  }

  Widget _buildAvatar(BuildContext context) {
    final isUser = message.role == MessageRole.user;
    return Container(
      width: 32,
      height: 32,
      decoration: BoxDecoration(
        gradient: isUser
            ? AppColors.gradientAccent
            : AppColors.gradientPrimary,
        borderRadius: BorderRadius.circular(10),
      ),
      child: Center(
        child: Text(
          isUser ? 'U' : 'AI',
          style: const TextStyle(
            color: Colors.white,
            fontSize: 13,
            fontWeight: FontWeight.w700,
          ),
        ),
      ),
    );
  }

  Widget _buildUserContent(BuildContext context, bool isDark) {
    return SelectableText(
      message.content,
      style: TextStyle(
        color: isDark ? Colors.white : AppColors.textPrimaryLight,
        fontSize: 15,
        height: 1.5,
      ),
    );
  }

  Widget _buildAssistantContent(BuildContext context, bool isDark) {
    if (message.content.isEmpty && isStreaming) {
      return _buildTypingIndicator();
    }

    return Column(
      crossAxisAlignment: CrossAxisAlignment.start,
      mainAxisSize: MainAxisSize.min,
      children: [
        MarkdownBody(
          data: message.content,
          selectable: true,
          styleSheet: MarkdownStyleSheet(
            p: TextStyle(
              fontSize: 15,
              height: 1.6,
              color: isDark ? AppColors.textPrimaryDark : AppColors.textPrimaryLight,
            ),
            h2: TextStyle(
              fontSize: 18,
              fontWeight: FontWeight.w600,
              color: isDark ? AppColors.textPrimaryDark : AppColors.textPrimaryLight,
            ),
            h3: TextStyle(
              fontSize: 16,
              fontWeight: FontWeight.w500,
              color: isDark ? AppColors.textPrimaryDark : AppColors.textPrimaryLight,
            ),
            code: TextStyle(
              fontSize: 13,
              color: AppColors.primary,
              backgroundColor: AppColors.primary.withAlpha(20),
            ),
            strong: TextStyle(
              fontWeight: FontWeight.w600,
              color: isDark ? AppColors.textPrimaryDark : AppColors.textPrimaryLight,
            ),
            blockquoteDecoration: BoxDecoration(
              border: Border(
                left: BorderSide(color: AppColors.primary, width: 3),
              ),
            ),
          ),
        ),
        if (isStreaming) _buildTypingIndicator(),
      ],
    );
  }

  Widget _buildTypingIndicator() {
    return const SizedBox(
      width: 24,
      height: 16,
      child: Padding(
        padding: EdgeInsets.only(top: 4),
        child: Text(
          '▊',
          style: TextStyle(
            color: AppColors.primary,
            fontSize: 16,
          ),
        ),
      ),
    );
  }
}
