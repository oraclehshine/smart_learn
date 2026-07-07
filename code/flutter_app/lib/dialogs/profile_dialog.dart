import 'package:flutter/material.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';
import '../state/profile_provider.dart';
import '../models/teacher_profile.dart';
import '../models/model_config.dart';
import 'teaching_profile_dialog.dart';
import 'model_config_dialog.dart';
import 'whitelist_dialog.dart';

Future<void> showProfileDialog(BuildContext context) {
  return showDialog(
    context: context,
    builder: (ctx) => const ProfileDialog(),
  );
}

class ProfileDialog extends ConsumerStatefulWidget {
  const ProfileDialog({super.key});

  @override
  ConsumerState<ProfileDialog> createState() => _ProfileDialogState();
}

class _ProfileDialogState extends ConsumerState<ProfileDialog> {
  @override
  Widget build(BuildContext context) {
    final state = ref.watch(profileProvider);
    final profile = state.profile;
    final configs = state.modelConfigs;

    return AlertDialog(
      titlePadding: EdgeInsets.zero,
      contentPadding: EdgeInsets.zero,
      title: Row(
        children: [
          const SizedBox(width: 24),
          const Text('个人中心', style: TextStyle(fontSize: 18, fontWeight: FontWeight.w600)),
          const Spacer(),
          IconButton(onPressed: () => Navigator.pop(context), icon: const Icon(Icons.close)),
        ],
      ),
      content: SizedBox(
        width: 560,
        child: SingleChildScrollView(
          padding: const EdgeInsets.symmetric(horizontal: 24),
          child: Column(
            crossAxisAlignment: CrossAxisAlignment.start,
            children: [
              _buildAvatarSection(context),
              const Divider(height: 32),
              _buildTeachingProfile(context, profile),
              const SizedBox(height: 16),
              _buildModelConfigs(context, configs),
              const SizedBox(height: 16),
              _buildWhitelistEntry(context),
              const SizedBox(height: 16),
              _buildSettings(context),
              const SizedBox(height: 24),
            ],
          ),
        ),
      ),
    );
  }

  Widget _buildAvatarSection(BuildContext context) {
    return Center(
      child: Column(
        children: [
          const SizedBox(height: 16),
          GestureDetector(
            onTap: () {
              Navigator.pop(context);
              showDialog(context: context, builder: (_) => const AvatarPickerDialog());
            },
            child: Container(
              width: 72,
              height: 72,
              decoration: BoxDecoration(
                shape: BoxShape.circle,
                gradient: const LinearGradient(
                  colors: [Color(0xFF6C5CE7), Color(0xFFA29BFE)],
                ),
              ),
              child: const Icon(Icons.person, color: Colors.white, size: 36),
            ),
          ),
          const SizedBox(height: 12),
          const Text('教师', style: TextStyle(fontSize: 16, fontWeight: FontWeight.w600)),
          Text('点击更换头像', style: TextStyle(fontSize: 12, color: Theme.of(context).colorScheme.onSurface.withAlpha(120))),
        ],
      ),
    );
  }

  Widget _buildTeachingProfile(BuildContext context, TeacherProfile p) {
    return Container(
      padding: const EdgeInsets.all(16),
      decoration: BoxDecoration(
        borderRadius: BorderRadius.circular(12),
        border: Border.all(color: Theme.of(context).dividerColor.withAlpha(60)),
      ),
      child: Column(
        crossAxisAlignment: CrossAxisAlignment.start,
        children: [
          Row(
            children: [
              const Text('教学画像', style: TextStyle(fontSize: 14, fontWeight: FontWeight.w600)),
              const Spacer(),
              TextButton(
                onPressed: () {
                  Navigator.pop(context);
                  showDialog(context: context, builder: (_) => TeachingProfileDialog(profile: p));
                },
                child: const Text('编辑'),
              ),
            ],
          ),
          const SizedBox(height: 8),
          _profileRow('教学风格', p.displayStyle),
          _profileRow('教授年级', p.grade),
          _profileRow('教授学科', p.displaySubject),
        ],
      ),
    );
  }

  Widget _profileRow(String label, String value) {
    return Padding(
      padding: const EdgeInsets.symmetric(vertical: 3),
      child: Row(
        children: [
          SizedBox(
            width: 70,
            child: Text(label, style: TextStyle(fontSize: 13, color: Theme.of(context).colorScheme.onSurface.withAlpha(150))),
          ),
          Text(value, style: const TextStyle(fontSize: 13, fontWeight: FontWeight.w500)),
        ],
      ),
    );
  }

  Widget _buildModelConfigs(BuildContext context, List<ModelConfig> configs) {
    return Container(
      padding: const EdgeInsets.all(16),
      decoration: BoxDecoration(
        borderRadius: BorderRadius.circular(12),
        border: Border.all(color: Theme.of(context).dividerColor.withAlpha(60)),
      ),
      child: Column(
        crossAxisAlignment: CrossAxisAlignment.start,
        children: [
          const Text('模型配置', style: TextStyle(fontSize: 14, fontWeight: FontWeight.w600)),
          const SizedBox(height: 8),
          ...configs.map((c) => _buildConfigRow(context, c)),
          const SizedBox(height: 8),
          Align(
            alignment: Alignment.centerLeft,
            child: TextButton.icon(
              onPressed: () => _showModelConfigDialog(null),
              icon: const Icon(Icons.add, size: 18),
              label: const Text('添加新模型配置'),
            ),
          ),
        ],
      ),
    );
  }

  Widget _buildConfigRow(BuildContext context, ModelConfig config) {
    final typeIcon = ModelType.icon(config.type);
    return InkWell(
      onTap: () => _showModelConfigDialog(config),
      borderRadius: BorderRadius.circular(8),
      child: Padding(
        padding: const EdgeInsets.symmetric(vertical: 6, horizontal: 8),
        child: Row(
          children: [
            Text(typeIcon, style: const TextStyle(fontSize: 16)),
            const SizedBox(width: 8),
            Expanded(
              child: Text(config.displayName, style: const TextStyle(fontSize: 13, fontWeight: FontWeight.w500)),
            ),
            Text(
              config.modelId,
              style: TextStyle(fontSize: 12, color: Theme.of(context).colorScheme.onSurface.withAlpha(150)),
            ),
            const SizedBox(width: 8),
            if (config.isDefault)
              Container(
                padding: const EdgeInsets.symmetric(horizontal: 6, vertical: 2),
                decoration: BoxDecoration(
                  color: const Color(0xFF00B894).withAlpha(20),
                  borderRadius: BorderRadius.circular(4),
                ),
                child: const Text('✓', style: TextStyle(color: Color(0xFF00B894), fontSize: 10)),
              ),
          ],
        ),
      ),
    );
  }

  void _showModelConfigDialog(ModelConfig? existing) {
    showDialog(
      context: context,
      builder: (_) => ModelConfigDialog(existing: existing),
    );
  }

  Widget _buildWhitelistEntry(BuildContext context) {
    return Container(
      padding: const EdgeInsets.all(16),
      decoration: BoxDecoration(
        borderRadius: BorderRadius.circular(12),
        border: Border.all(color: Theme.of(context).dividerColor.withAlpha(60)),
      ),
      child: Row(
        children: [
          const Text('审批白名单', style: TextStyle(fontSize: 14, fontWeight: FontWeight.w600)),
          const Spacer(),
          TextButton(onPressed: () => _openWhitelist(context), child: const Text('管理')),
        ],
      ),
    );
  }

  void _openWhitelist(BuildContext context) {
    Navigator.pop(context);
    showDialog(context: context, builder: (_) => const WhitelistDialog());
  }

  Widget _buildSettings(BuildContext context) {
    return Container(
      padding: const EdgeInsets.all(16),
      decoration: BoxDecoration(
        borderRadius: BorderRadius.circular(12),
        border: Border.all(color: Theme.of(context).dividerColor.withAlpha(60)),
      ),
      child: Column(
        crossAxisAlignment: CrossAxisAlignment.start,
        children: [
          const Text('应用设置', style: TextStyle(fontSize: 14, fontWeight: FontWeight.w600)),
          const SizedBox(height: 8),
          Row(
            children: [
              const Text('主题模式:'),
              const SizedBox(width: 12),
              DropdownButton<String>(
                value: '跟随系统',
                items: const [
                  DropdownMenuItem(value: '跟随系统', child: Text('跟随系统')),
                  DropdownMenuItem(value: '浅色', child: Text('浅色')),
                  DropdownMenuItem(value: '深色', child: Text('深色')),
                ],
                onChanged: (_) {},
                underline: const SizedBox(),
              ),
              const Spacer(),
              const Text('后端端口:'),
              const SizedBox(width: 12),
              SizedBox(
                width: 80,
                child: TextField(
                  decoration: const InputDecoration(
                    hintText: '8001',
                    isDense: true,
                    contentPadding: EdgeInsets.symmetric(horizontal: 8, vertical: 8),
                  ),
                  controller: TextEditingController(text: '8001'),
                ),
              ),
            ],
          ),
        ],
      ),
    );
  }
}

// ─── Avatar Picker ───

class AvatarPickerDialog extends StatelessWidget {
  const AvatarPickerDialog({super.key});

  static const _presets = ['🧑‍🏫', '📐', '📏', '📊', '🎓', '✏️'];

  @override
  Widget build(BuildContext context) {
    return AlertDialog(
      title: const Text('设置头像'),
      content: SizedBox(
        width: 360,
        child: Column(
          mainAxisSize: MainAxisSize.min,
          children: [
            Row(
              mainAxisAlignment: MainAxisAlignment.spaceEvenly,
              children: [
                _ActionChip(icon: Icons.camera_alt, label: '拍照', onTap: () {}),
                _ActionChip(icon: Icons.photo_library, label: '选择文件', onTap: () {}),
                _ActionChip(icon: Icons.close, label: '移除', onTap: () {}),
              ],
            ),
            const SizedBox(height: 16),
            const Text('预设头像:', style: TextStyle(fontSize: 13)),
            const SizedBox(height: 8),
            Wrap(
              spacing: 8,
              children: _presets.map((emoji) {
                return InkWell(
                  onTap: () => Navigator.pop(context),
                  borderRadius: BorderRadius.circular(8),
                  child: Container(
                    padding: const EdgeInsets.all(8),
                    decoration: BoxDecoration(
                      borderRadius: BorderRadius.circular(8),
                      border: Border.all(color: Theme.of(context).dividerColor),
                    ),
                    child: Text(emoji, style: const TextStyle(fontSize: 24)),
                  ),
                );
              }).toList(),
            ),
          ],
        ),
      ),
    );
  }
}

class _ActionChip extends StatelessWidget {
  final IconData icon;
  final String label;
  final VoidCallback onTap;
  const _ActionChip({required this.icon, required this.label, required this.onTap});

  @override
  Widget build(BuildContext context) {
    return InkWell(
      onTap: onTap,
      borderRadius: BorderRadius.circular(8),
      child: Padding(
        padding: const EdgeInsets.all(12),
        child: Column(
          children: [
            Icon(icon, size: 24, color: Theme.of(context).colorScheme.primary),
            const SizedBox(height: 4),
            Text(label, style: const TextStyle(fontSize: 12)),
          ],
        ),
      ),
    );
  }
}
