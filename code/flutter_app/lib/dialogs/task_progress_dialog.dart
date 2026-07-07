import 'package:flutter/material.dart';

class TaskProgressDialog extends StatefulWidget {
  final String title;
  final List<String> steps;
  final int currentStep;
  final bool isComplete;
  final String? error;

  const TaskProgressDialog({
    super.key,
    required this.title,
    required this.steps,
    this.currentStep = 0,
    this.isComplete = false,
    this.error,
  });

  @override
  State<TaskProgressDialog> createState() => _TaskProgressDialogState();
}

class _TaskProgressDialogState extends State<TaskProgressDialog> {
  @override
  Widget build(BuildContext context) {
    return AlertDialog(
      title: Row(
        children: [
          Text(widget.title, style: const TextStyle(fontSize: 18, fontWeight: FontWeight.w600)),
          const Spacer(),
          if (!widget.isComplete && widget.error == null)
            const SizedBox(width: 20, height: 20, child: CircularProgressIndicator(strokeWidth: 2)),
        ],
      ),
      content: SizedBox(
        width: 400,
        child: Column(
          mainAxisSize: MainAxisSize.min,
          children: widget.steps.asMap().entries.map((entry) {
            final i = entry.key;
            final step = entry.value;
            final done = i < widget.currentStep;
            final active = i == widget.currentStep;
            final icon = done ? Icons.check_circle : active ? Icons.circle : Icons.circle_outlined;
            final color = done ? const Color(0xFF00B894) : active ? const Color(0xFF6C5CE7) : Colors.grey;

            return Padding(
              padding: const EdgeInsets.symmetric(vertical: 6),
              child: Row(
                children: [
                  AnimatedContainer(
                    duration: const Duration(milliseconds: 200),
                    child: Icon(icon, size: 20, color: color),
                  ),
                  const SizedBox(width: 12),
                  Text(step, style: TextStyle(fontSize: 14, color: active ? null : Colors.grey, fontWeight: active ? FontWeight.w600 : FontWeight.w400)),
                ],
              ),
            );
          }).toList(),
        ),
      ),
      actions: [
        if (widget.error != null) ...[
          Text(widget.error!, style: const TextStyle(color: Color(0xFFE17055), fontSize: 13)),
          const SizedBox(width: 8),
        ],
        if (widget.isComplete || widget.error != null)
          FilledButton(onPressed: () => Navigator.pop(context), child: const Text('关闭'))
        else
          TextButton(onPressed: () => Navigator.pop(context), child: const Text('取消')),
      ],
    );
  }
}
