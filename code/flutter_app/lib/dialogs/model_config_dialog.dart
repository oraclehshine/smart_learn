import 'package:flutter/material.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:uuid/uuid.dart';
import '../models/model_config.dart';
import '../state/profile_provider.dart';

class ModelConfigDialog extends ConsumerStatefulWidget {
  final ModelConfig? existing;

  const ModelConfigDialog({super.key, this.existing});

  @override
  ConsumerState<ModelConfigDialog> createState() => _ModelConfigDialogState();
}

class _ModelConfigDialogState extends ConsumerState<ModelConfigDialog> {
  late String _type;
  late TextEditingController _nameCtrl;
  late TextEditingController _urlCtrl;
  late TextEditingController _modelIdCtrl;
  late TextEditingController _apiKeyCtrl;
  bool _showKey = false;
  bool _testing = false;
  String? _testResult;

  bool get isEditing => widget.existing != null;

  @override
  void initState() {
    super.initState();
    _type = widget.existing?.type ?? ModelType.llm;
    _nameCtrl = TextEditingController(text: widget.existing?.name ?? '');
    _urlCtrl = TextEditingController(text: widget.existing?.url ?? '');
    _modelIdCtrl = TextEditingController(text: widget.existing?.modelId ?? '');
    _apiKeyCtrl = TextEditingController(text: widget.existing?.apiKey ?? '');
    _showKey = widget.existing == null;
  }

  @override
  void dispose() {
    _nameCtrl.dispose();
    _urlCtrl.dispose();
    _modelIdCtrl.dispose();
    _apiKeyCtrl.dispose();
    super.dispose();
  }

  void _testConnection() async {
    final config = ModelConfig(
      id: widget.existing?.id ?? '',
      type: _type,
      url: _urlCtrl.text.trim(),
      modelId: _modelIdCtrl.text.trim(),
      apiKey: _apiKeyCtrl.text.trim(),
    );
    setState(() {
      _testing = true;
      _testResult = null;
    });
    final result = await ref.read(profileProvider.notifier).testConnection(config);
    setState(() {
      _testing = false;
      _testResult = result['success'] == true
          ? '✓ 连接成功 (${result['latency_ms']}ms)'
          : '✗ ${result['error']}';
    });
  }

  void _save() {
    final notifier = ref.read(profileProvider.notifier);
    final config = ModelConfig(
      id: widget.existing?.id ?? const Uuid().v4(),
      type: _type,
      name: _nameCtrl.text.trim().isEmpty ? null : _nameCtrl.text.trim(),
      url: _urlCtrl.text.trim(),
      modelId: _modelIdCtrl.text.trim(),
      apiKey: _apiKeyCtrl.text.trim(),
      isDefault: widget.existing?.isDefault ?? false,
    );
    notifier.saveModelConfig(config);
    Navigator.pop(context);
  }

  @override
  Widget build(BuildContext context) {
    return AlertDialog(
      title: Text(
        isEditing ? '编辑模型配置' : '添加新模型配置',
        style: const TextStyle(fontSize: 18, fontWeight: FontWeight.w600),
      ),
      content: SizedBox(
        width: 420,
        child: SingleChildScrollView(
          child: Column(
            mainAxisSize: MainAxisSize.min,
            crossAxisAlignment: CrossAxisAlignment.start,
            children: [
              if (!isEditing) ...[
                const Text('模型类型', style: TextStyle(fontSize: 13, fontWeight: FontWeight.w500)),
                const SizedBox(height: 6),
                DropdownButtonFormField<String>(
                  value: _type,
                  items: ModelType.all.map((t) => DropdownMenuItem(
                    value: t,
                    child: Text('${ModelType.icon(t)} ${ModelType.displayName(t)}'),
                  )).toList(),
                  onChanged: (v) => setState(() => _type = v!),
                  decoration: const InputDecoration(
                    isDense: true,
                    contentPadding: EdgeInsets.symmetric(horizontal: 12, vertical: 10),
                  ),
                ),
                const SizedBox(height: 14),
              ],
              _buildField('配置名称 (选填)', _nameCtrl),
              _buildField('API 端点', _urlCtrl),
              _buildField('模型 ID', _modelIdCtrl),
              const Text('API 密钥', style: TextStyle(fontSize: 13, fontWeight: FontWeight.w500)),
              const SizedBox(height: 6),
              Row(
                children: [
                  Expanded(
                    child: TextField(
                      controller: _apiKeyCtrl,
                      obscureText: !_showKey,
                      decoration: const InputDecoration(
                        isDense: true,
                        contentPadding: EdgeInsets.symmetric(horizontal: 12, vertical: 10),
                      ),
                    ),
                  ),
                  IconButton(
                    icon: Icon(_showKey ? Icons.visibility_off : Icons.visibility, size: 20),
                    onPressed: () => setState(() => _showKey = !_showKey),
                    tooltip: _showKey ? '隐藏密钥' : '显示密钥',
                  ),
                ],
              ),
              if (_testResult != null) ...[
                const SizedBox(height: 12),
                Text(
                  _testResult!,
                  style: TextStyle(
                    fontSize: 13,
                    color: _testResult!.startsWith('✓')
                        ? const Color(0xFF00B894)
                        : const Color(0xFFE17055),
                  ),
                ),
              ],
            ],
          ),
        ),
      ),
      actions: [
        if (widget.existing != null)
          TextButton(
            onPressed: () {
              ref.read(profileProvider.notifier).deleteModelConfig(widget.existing!.id);
              Navigator.pop(context);
            },
            child: const Text('删除', style: TextStyle(color: Color(0xFFE17055))),
          ),
        TextButton(onPressed: () => Navigator.pop(context), child: const Text('取消')),
        TextButton(
          onPressed: _testing ? null : _testConnection,
          child: Text(_testing ? '测试中...' : '测试连接'),
        ),
        FilledButton(onPressed: _save, child: const Text('保存')),
      ],
    );
  }

  Widget _buildField(String label, TextEditingController ctrl) {
    return Column(
      crossAxisAlignment: CrossAxisAlignment.start,
      children: [
        Text(label, style: const TextStyle(fontSize: 13, fontWeight: FontWeight.w500)),
        const SizedBox(height: 6),
        TextField(
          controller: ctrl,
          decoration: const InputDecoration(
            isDense: true,
            contentPadding: EdgeInsets.symmetric(horizontal: 12, vertical: 10),
          ),
        ),
        const SizedBox(height: 14),
      ],
    );
  }
}
