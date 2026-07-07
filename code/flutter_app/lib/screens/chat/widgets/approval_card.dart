import 'package:flutter/material.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';
import '../../../models/approval_request.dart';
import '../../../state/approval_provider.dart';
import '../../../state/process_provider.dart';

class ApprovalCard extends ConsumerWidget {
  final ApprovalRequest request;

  const ApprovalCard({super.key, required this.request});

  @override
  Widget build(BuildContext context, WidgetRef ref) {
    final color = switch (request.status) {
      ApprovalStatus.pending => const Color(0xFFFDCB6E), // orange
      ApprovalStatus.approved => const Color(0xFF00B894), // green
      ApprovalStatus.denied => const Color(0xFFE17055), // red
      ApprovalStatus.expired => Colors.grey,
    };

    final icon = switch (request.status) {
      ApprovalStatus.pending => Icons.warning_amber_rounded,
      ApprovalStatus.approved => Icons.check_circle,
      ApprovalStatus.denied => Icons.cancel,
      ApprovalStatus.expired => Icons.timer_off,
    };

    return Container(
      margin: const EdgeInsets.symmetric(vertical: 8),
      decoration: BoxDecoration(
        color: Theme.of(context).colorScheme.surface.withAlpha(220),
        borderRadius: BorderRadius.circular(12),
        border: Border(
          left: BorderSide(color: color, width: 4),
        ),
        boxShadow: [
          BoxShadow(
            color: color.withAlpha(25),
            blurRadius: 8,
            offset: const Offset(0, 2),
          ),
        ],
      ),
      child: Column(
        crossAxisAlignment: CrossAxisAlignment.start,
        children: [
          Padding(
            padding: const EdgeInsets.fromLTRB(16, 12, 16, 0),
            child: Row(
              children: [
                Icon(icon, size: 20, color: color),
                const SizedBox(width: 8),
                Text(
                  _buildTitle(),
                  style: TextStyle(fontSize: 14, fontWeight: FontWeight.w600, color: color),
                ),
                if (request.status == ApprovalStatus.pending) ...[
                  const Spacer(),
                  _PulseDot(color: color),
                ],
              ],
            ),
          ),
          Padding(
            padding: const EdgeInsets.fromLTRB(16, 8, 16, 12),
            child: Column(
              crossAxisAlignment: CrossAxisAlignment.start,
              children: [
                Text('工具: ${request.toolName}', style: const TextStyle(fontSize: 13)),
                const SizedBox(height: 4),
                Text(
                  request.description,
                  style: TextStyle(fontSize: 12, color: Theme.of(context).colorScheme.onSurface.withAlpha(180)),
                  maxLines: 3,
                  overflow: TextOverflow.ellipsis,
                ),
                const SizedBox(height: 4),
                Text('风险: ${request.riskLabel}', style: const TextStyle(fontSize: 12)),
              ],
            ),
          ),
          if (request.status == ApprovalStatus.pending)
            _buildActions(context, ref),
        ],
      ),
    );
  }

  String _buildTitle() => switch (request.status) {
        ApprovalStatus.pending => '敏感操作确认',
        ApprovalStatus.approved => '已允许 · ${request.toolName}',
        ApprovalStatus.denied => '已拒绝 · ${request.toolName}',
        ApprovalStatus.expired => '审批超时 · ${request.toolName}',
      };

  Widget _buildActions(BuildContext context, WidgetRef ref) {
    return Padding(
      padding: const EdgeInsets.fromLTRB(12, 0, 12, 8),
      child: Row(
        mainAxisAlignment: MainAxisAlignment.end,
        children: [
          TextButton(
            onPressed: () {
              final aiService = ref.read(aiServiceProvider);
              aiService.cancelApproval(request.id);
              ref.read(approvalProvider.notifier).deny(request.id);
            },
            child: const Text('拒绝'),
          ),
          const SizedBox(width: 8),
          FilledButton(
            onPressed: () {
              final aiService = ref.read(aiServiceProvider);
              aiService.confirmApproval(request.id);
              ref.read(approvalProvider.notifier).approve(request.id);
            },
            child: const Text('允许本次'),
          ),
          const SizedBox(width: 8),
          FilledButton.icon(
            onPressed: () {
              final aiService = ref.read(aiServiceProvider);
              aiService.confirmApproval(request.id);
              ref.read(approvalProvider.notifier).approve(request.id);
              // Add to whitelist
              final approvalNotifier = ref.read(approvalProvider.notifier);
              approvalNotifier.addToWhitelist(request.toolName, '');
            },
            icon: const Icon(Icons.star, size: 16),
            label: const Text('始终允许'),
            style: FilledButton.styleFrom(
              backgroundColor: const Color(0xFF00B894),
            ),
          ),
        ],
      ),
    );
  }
}

class _PulseDot extends StatefulWidget {
  final Color color;
  const _PulseDot({required this.color});

  @override
  State<_PulseDot> createState() => _PulseDotState();
}

class _PulseDotState extends State<_PulseDot> with SingleTickerProviderStateMixin {
  late AnimationController _controller;

  @override
  void initState() {
    super.initState();
    _controller = AnimationController(
      vsync: this,
      duration: const Duration(seconds: 1),
    )..repeat(reverse: true);
  }

  @override
  void dispose() {
    _controller.dispose();
    super.dispose();
  }

  @override
  Widget build(BuildContext context) {
    return AnimatedBuilder(
      animation: _controller,
      builder: (context, child) {
        return Container(
          width: 8,
          height: 8,
          decoration: BoxDecoration(
            shape: BoxShape.circle,
            color: widget.color.withAlpha((150 + (_controller.value * 105)).toInt()),
          ),
        );
      },
    );
  }
}

// Use Flutter's built-in AnimatedBuilder, no custom class needed.
