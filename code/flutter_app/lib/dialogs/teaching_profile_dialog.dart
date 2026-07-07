import 'package:flutter/material.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';
import '../state/profile_provider.dart';
import '../models/teacher_profile.dart';

class TeachingProfileDialog extends ConsumerStatefulWidget {
  final TeacherProfile profile;

  const TeachingProfileDialog({super.key, required this.profile});

  @override
  ConsumerState<TeachingProfileDialog> createState() => _TeachingProfileDialogState();
}

class _TeachingProfileDialogState extends ConsumerState<TeachingProfileDialog> {
  late String _style;
  late String _grade;
  late String _subject;
  late TextEditingController _customStyleCtrl;
  late TextEditingController _customSubjectCtrl;

  @override
  void initState() {
    super.initState();
    _style = widget.profile.style;
    _grade = widget.profile.grade;
    _subject = widget.profile.subject;
    _customStyleCtrl = TextEditingController(text: widget.profile.customStyle ?? '');
    _customSubjectCtrl = TextEditingController(text: widget.profile.customSubject ?? '');
  }

  @override
  void dispose() {
    _customStyleCtrl.dispose();
    _customSubjectCtrl.dispose();
    super.dispose();
  }

  @override
  Widget build(BuildContext context) {
    return AlertDialog(
      title: const Text('教学画像', style: TextStyle(fontSize: 18, fontWeight: FontWeight.w600)),
      content: SizedBox(
        width: 420,
        child: SingleChildScrollView(
          child: Column(
            crossAxisAlignment: CrossAxisAlignment.start,
            mainAxisSize: MainAxisSize.min,
            children: [
              const Text('教学风格', style: TextStyle(fontSize: 14, fontWeight: FontWeight.w600)),
              const SizedBox(height: 8),
              Wrap(
                spacing: 8,
                children: TeachingStyle.all.map((s) => ChoiceChip(
                  label: Text(s),
                  selected: _style == s,
                  onSelected: (_) => setState(() => _style = s),
                )).toList(),
              ),
              if (_style == TeachingStyle.custom) ...[
                const SizedBox(height: 8),
                TextField(
                  controller: _customStyleCtrl,
                  decoration: const InputDecoration(
                    hintText: '输入自定义教学风格',
                    isDense: true,
                    contentPadding: EdgeInsets.symmetric(horizontal: 12, vertical: 10),
                  ),
                ),
              ],
              const SizedBox(height: 20),
              const Text('教授年级', style: TextStyle(fontSize: 14, fontWeight: FontWeight.w600)),
              const SizedBox(height: 8),
              Wrap(
                spacing: 8,
                children: GradeLevel.all.map((g) => ChoiceChip(
                  label: Text(g),
                  selected: _grade == g,
                  onSelected: (_) => setState(() => _grade = g),
                )).toList(),
              ),
              const SizedBox(height: 20),
              const Text('教授学科', style: TextStyle(fontSize: 14, fontWeight: FontWeight.w600)),
              const SizedBox(height: 8),
              Wrap(
                spacing: 8,
                children: Subject.all.map((s) => ChoiceChip(
                  label: Text(s),
                  selected: _subject == s,
                  onSelected: (_) => setState(() => _subject = s),
                )).toList(),
              ),
              if (_subject == Subject.custom) ...[
                const SizedBox(height: 8),
                TextField(
                  controller: _customSubjectCtrl,
                  decoration: const InputDecoration(
                    hintText: '输入自定义学科',
                    isDense: true,
                    contentPadding: EdgeInsets.symmetric(horizontal: 12, vertical: 10),
                  ),
                ),
              ],
            ],
          ),
        ),
      ),
      actions: [
        TextButton(onPressed: () => Navigator.pop(context), child: const Text('取消')),
        FilledButton(
          onPressed: () {
            final notifier = ref.read(profileProvider.notifier);
            notifier.saveProfile(TeacherProfile(
              style: _style,
              grade: _grade,
              subject: _subject,
              customStyle: _style == TeachingStyle.custom ? _customStyleCtrl.text : null,
              customSubject: _subject == Subject.custom ? _customSubjectCtrl.text : null,
            ));
            Navigator.pop(context);
          },
          child: const Text('保存画像'),
        ),
      ],
    );
  }
}
