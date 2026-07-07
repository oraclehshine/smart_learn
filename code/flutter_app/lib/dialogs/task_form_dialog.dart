import 'package:flutter/material.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';
import '../models/task_info.dart';

class TaskFormDialog extends ConsumerStatefulWidget {
  final TaskType taskType;

  const TaskFormDialog({super.key, required this.taskType});

  @override
  ConsumerState<TaskFormDialog> createState() => _TaskFormDialogState();
}

class _TaskFormDialogState extends ConsumerState<TaskFormDialog> {
  final _formKey = GlobalKey<FormState>();

  @override
  Widget build(BuildContext context) {
    final info = TaskInfo.fromType(widget.taskType);

    return AlertDialog(
      title: Row(
        children: [
          Container(
            width: 36, height: 36,
            decoration: BoxDecoration(
              gradient: const LinearGradient(colors: [Color(0xFF6C5CE7), Color(0xFFA29BFE)]),
              borderRadius: BorderRadius.circular(10),
            ),
            child: Text(info.icon, style: const TextStyle(fontSize: 18)),
          ),
          const SizedBox(width: 12),
          Text(info.label, style: const TextStyle(fontSize: 18, fontWeight: FontWeight.w600)),
          const Spacer(),
          IconButton(onPressed: () => Navigator.pop(context), icon: const Icon(Icons.close)),
        ],
      ),
      content: SizedBox(
        width: 460,
        child: Form(
          key: _formKey,
          child: _buildForm(context, widget.taskType),
        ),
      ),
      actions: [
        TextButton(onPressed: () => Navigator.pop(context), child: const Text('取消')),
        FilledButton(
          onPressed: () {
            if (_formKey.currentState!.validate()) {
              Navigator.pop(context, _collectParams(widget.taskType));
            }
          },
          child: const Text('开始执行'),
        ),
      ],
    );
  }

  Widget _buildForm(BuildContext context, TaskType type) {
    switch (type) {
      case TaskType.knowledgeAssistant:
        return _buildSingleField('知识点名称', 'knowledge_point');
      case TaskType.lessonPlan:
        return _buildLessonForm();
      case TaskType.pptGeneration:
        return _buildPptForm();
      case TaskType.errorAnalysis:
        return _buildSingleField('题目内容', 'content', maxLines: 5);
      case TaskType.paperGeneration:
        return _buildSingleField('试卷描述', 'description', maxLines: 3);
    }
  }

  Widget _buildSingleField(String label, String key, {int maxLines = 1}) {
    return TextFormField(
      decoration: InputDecoration(
        labelText: label,
        border: OutlineInputBorder(borderRadius: BorderRadius.circular(10)),
      ),
      maxLines: maxLines,
      validator: (v) => (v == null || v.trim().isEmpty) ? '请输入$label' : null,
      onSaved: (v) => _params[key] = v ?? '',
    );
  }

  final Map<String, dynamic> _params = {};

  Widget _buildLessonForm() {
    return Column(
      mainAxisSize: MainAxisSize.min,
      children: [
        TextFormField(
          decoration: const InputDecoration(
            labelText: '知识点 (必填)',
            border: OutlineInputBorder(),
          ),
          validator: (v) => (v == null || v.trim().isEmpty) ? '请输入知识点' : null,
          onSaved: (v) => _params['knowledge_point'] = v ?? '',
        ),
        const SizedBox(height: 12),
        TextFormField(
          decoration: const InputDecoration(labelText: '课时数', hintText: '例如: 2'),
          onSaved: (v) => _params['hours'] = v ?? '',
        ),
        const SizedBox(height: 12),
        TextFormField(
          decoration: const InputDecoration(labelText: '教学目标 (选填)'),
          maxLines: 2,
          onSaved: (v) => _params['goals'] = v ?? '',
        ),
      ],
    );
  }

  Widget _buildPptForm() {
    return Column(
      mainAxisSize: MainAxisSize.min,
      children: [
        TextFormField(
          decoration: const InputDecoration(labelText: '知识点 (必填)'),
          validator: (v) => (v == null || v.trim().isEmpty) ? '请输入知识点' : null,
          onSaved: (v) => _params['knowledge_point'] = v ?? '',
        ),
        const SizedBox(height: 12),
        TextFormField(
          decoration: const InputDecoration(labelText: '页数范围', hintText: '例如: 10-15'),
          onSaved: (v) => _params['pages'] = v ?? '',
        ),
        const SizedBox(height: 12),
        DropdownButtonFormField<String>(
          value: '简约',
          items: const [
            DropdownMenuItem(value: '简约', child: Text('简约')),
            DropdownMenuItem(value: '课堂', child: Text('课堂')),
            DropdownMenuItem(value: '正式', child: Text('正式')),
          ],
          onChanged: (v) {
            if (v != null) _params['style'] = v;
          },
          decoration: const InputDecoration(labelText: '风格'),
        ),
      ],
    );
  }

  Map<String, dynamic> _collectParams(TaskType type) {
    _formKey.currentState!.save();
    return Map<String, dynamic>.from(_params);
  }
}
