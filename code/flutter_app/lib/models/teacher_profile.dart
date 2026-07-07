class TeachingStyle {
  static const heuristic = '启发式';
  static const lecture = '讲授式';
  static const inquiry = '探究式';
  static const practice = '练习式';
  static const custom = '自定义';

  static const List<String> all = [heuristic, lecture, inquiry, practice, custom];
}

class GradeLevel {
  static const grade10 = '高一';
  static const grade11 = '高二';
  static const grade12 = '高三';
  static const juniorHigh = '初中';
  static const primary = '小学';

  static const List<String> all = [grade10, grade11, grade12, juniorHigh, primary];
}

class Subject {
  static const math = '数学';
  static const physics = '物理';
  static const chemistry = '化学';
  static const custom = '自定义';

  static const List<String> all = [math, physics, chemistry, custom];
}

class TeacherProfile {
  final String style;
  final String grade;
  final String subject;
  final String? customStyle;
  final String? customSubject;

  const TeacherProfile({
    this.style = TeachingStyle.heuristic,
    this.grade = GradeLevel.grade10,
    this.subject = Subject.math,
    this.customStyle,
    this.customSubject,
  });

  String get displayStyle => style == TeachingStyle.custom ? (customStyle ?? '自定义') : style;
  String get displaySubject => subject == Subject.custom ? (customSubject ?? '自定义') : subject;

  Map<String, dynamic> toJson() => {
        'style': style,
        'grade': grade,
        'subject': subject,
        if (customStyle != null) 'custom_style': customStyle,
        if (customSubject != null) 'custom_subject': customSubject,
      };

  factory TeacherProfile.fromJson(Map<String, dynamic> json) => TeacherProfile(
        style: json['style'] as String? ?? TeachingStyle.heuristic,
        grade: json['grade'] as String? ?? GradeLevel.grade10,
        subject: json['subject'] as String? ?? Subject.math,
        customStyle: json['custom_style'] as String?,
        customSubject: json['custom_subject'] as String?,
      );

  TeacherProfile copyWith({
    String? style,
    String? grade,
    String? subject,
    String? customStyle,
    String? customSubject,
  }) =>
      TeacherProfile(
        style: style ?? this.style,
        grade: grade ?? this.grade,
        subject: subject ?? this.subject,
        customStyle: customStyle ?? this.customStyle,
        customSubject: customSubject ?? this.customSubject,
      );
}
