import 'package:flutter_riverpod/flutter_riverpod.dart';
import '../../../core/network/api_client.dart';
import '../../../shared/models/models.dart';

final dashboardProvider = FutureProvider.autoDispose<DashboardData>((ref) async {
  final api = ref.read(apiClientProvider);
  final json = await api.get('/dashboard');
  return DashboardData.fromJson(json);
});

// Manual refresh trigger
final dashboardRefreshProvider = StateProvider<int>((ref) => 0);

// Convenience to force refresh
void refreshDashboard(WidgetRef ref) {
  ref.invalidate(dashboardProvider);
}
