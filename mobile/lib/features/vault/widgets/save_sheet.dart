import 'package:flutter/material.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';
import '../../../core/theme/app_colors.dart';
import '../../../core/theme/app_typography.dart';
import '../../../core/utils/formatters.dart';
import '../../../core/network/api_client.dart';
import '../../../shared/widgets/stash_button.dart';
import '../../dashboard/providers/dashboard_provider.dart';

class SaveSheet extends ConsumerStatefulWidget {
  const SaveSheet({super.key});
  @override
  ConsumerState<SaveSheet> createState() => _SaveSheetState();
}

class _SaveSheetState extends ConsumerState<SaveSheet> {
  final _ctrl = TextEditingController();
  bool _loading = false;
  String? _success;

  final _presets = [50, 100, 200, 500];

  Future<void> _save(double amount) async {
    setState(() { _loading = true; _success = null; });
    try {
      final res = await ref.read(apiClientProvider).post('/vault/save', data: {'amount': amount});
      setState(() => _success = 'Saved ${Fmt.inr(amount)}! Vault: ${Fmt.inr(res['new_vault_balance'] ?? 0)}');
      ref.invalidate(dashboardProvider);
    } catch (e) {
      setState(() => _success = 'Failed: $e');
    }
    setState(() => _loading = false);
  }

  @override
  Widget build(BuildContext context) {
    return Container(
      padding: EdgeInsets.only(bottom: MediaQuery.of(context).viewInsets.bottom),
      decoration: const BoxDecoration(color: AppColors.surface, borderRadius: BorderRadius.vertical(top: Radius.circular(24))),
      child: Padding(
        padding: const EdgeInsets.fromLTRB(24, 16, 24, 32),
        child: Column(mainAxisSize: MainAxisSize.min, crossAxisAlignment: CrossAxisAlignment.start, children: [
          Center(child: Container(width: 40, height: 4, decoration: BoxDecoration(borderRadius: BorderRadius.circular(2), color: AppColors.cardBorder))),
          const SizedBox(height: 20),
          Text('Save to vault 💰', style: AppTypography.h3),
          const SizedBox(height: 4),
          Text('That spare change just got serious.', style: AppTypography.bodySmall),
          const SizedBox(height: 20),
          Wrap(spacing: 10, children: _presets.map((p) => GestureDetector(
            onTap: () => _ctrl.text = p.toString(),
            child: Container(
              padding: const EdgeInsets.symmetric(horizontal: 18, vertical: 10),
              decoration: BoxDecoration(borderRadius: BorderRadius.circular(999), color: AppColors.surfaceLight, border: Border.all(color: AppColors.cardBorder)),
              child: Text('₹$p', style: AppTypography.bodyMedium),
            ),
          )).toList()),
          const SizedBox(height: 16),
          TextField(
            controller: _ctrl,
            style: AppTypography.numMedium,
            keyboardType: TextInputType.number,
            decoration: InputDecoration(hintText: '₹ amount', prefixIcon: const Padding(padding: EdgeInsets.all(14), child: Text('₹', style: TextStyle(fontSize: 20, color: AppColors.purple)))),
          ),
          if (_success != null) ...[
            const SizedBox(height: 12),
            Text(_success!, style: AppTypography.bodySmall.copyWith(color: _success!.startsWith('Saved') ? AppColors.success : AppColors.danger)),
          ],
          const SizedBox(height: 24),
          StashButton(label: 'Save Now', icon: Icons.savings, loading: _loading, onPressed: () {
            final amt = double.tryParse(_ctrl.text);
            if (amt != null && amt > 0) _save(amt);
          }),
        ]),
      ),
    );
  }
}
