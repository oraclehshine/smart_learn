import 'package:flutter_test/flutter_test.dart';
import 'package:smart_learn_app/app.dart';

void main() {
  testWidgets('App renders smoke test', (WidgetTester tester) async {
    await tester.pumpWidget(const SmartLearnApp());
    // Verify the app starts with the splash screen
    expect(find.text('Smart Learn'), findsOneWidget);
  });
}
