import 'package:flutter/material.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:go_router/go_router.dart';
import 'package:flutter_animate/flutter_animate.dart';
import '../../../core/theme/app_colors.dart';
import '../../../core/theme/app_typography.dart';
import '../../../core/utils/formatters.dart';
import '../../../shared/widgets/glass_card.dart';
import '../../../shared/widgets/drip_score_ring.dart';
import '../../../shared/widgets/badges.dart';
import '../../../shared/models/models.dart';
import '../providers/dashboard_provider.dart';
import '../../../features/vault/widgets/save_sheet.dart';
import '../../../features/vault/widgets/roundup_sheet.dart';
import '../../../features/vault/widgets/withdraw_sheet.dart';
import '../../../features/invest/widgets/ai_suggestion_sheet.dart';

class DashboardScreen extends ConsumerWidget {
  const DashboardScreen({super.key});

  @override
  Widget build(BuildContext context, WidgetRef ref) {
    final dash = ref.watch(dashboardProvider);

    return Scaffold(
      body: dash.when(
        loading: () => const Center(child: CircularProgressIndicator(color: AppColors.purple)),
        error: (e, _) => Center(child: Column(mainAxisSize: MainAxisSize.min, children: [
          Text('Failed to load', style: AppTypography.bodyLarge),
          const SizedBox(height: 12),
          TextButton(onPressed: () => ref.invalidate(dashboardProvider), child: const Text('Retry')),
        ])),
        data: (d) => RefreshIndicator(
          color: AppColors.purple,
          backgroundColor: AppColors.surface,
          onRefresh: () async => ref.invalidate(dashboardProvider),
          child: CustomScrollView(
            physics: const AlwaysScrollableScrollPhysics(parent: BouncingScrollPhysics()),
            slivers: [
              // ── App bar ─────────────────────────────────────
              SliverAppBar(
                floating: true,
                backgroundColor: AppColors.bg,
                title: Text('StashClash', style: AppTypography.h3.copyWith(fontSize: 22)),
                actions: [
                  IconButton(icon: const Icon(Icons.notifications_outlined), onPressed: () => context.push('/notifications')),
                  IconButton(icon: const Icon(Icons.settings_outlined), onPressed: () => context.push('/settings')),
                ],
              ),
              SliverPadding(
                padding: const EdgeInsets.symmetric(horizontal: 20),
                sliver: SliverList(delegate: SliverChildListDelegate([
                  const SizedBox(height: 4),

                  // ── Score hero ──────────────────────────────
                  _ScoreHero(d: d).animate().fadeIn(duration: 500.ms),
                  const SizedBox(height: 20),

                  // ── Villain / redemption banner ─────────────
                  if (d.villainArc) _VillainBanner().animate().fadeIn(duration: 400.ms),
                  if (d.redemptionActive) _RedemptionBanner().animate().fadeIn(duration: 400.ms),

                  // ── Vault card ──────────────────────────────
                  _VaultCard(d: d).animate().fadeIn(delay: 100.ms, duration: 400.ms).slideY(begin: 0.1),
                  const SizedBox(height: 16),

                  // ── Quick actions ───────────────────────────
                  _QuickActions(d: d).animate().fadeIn(delay: 200.ms, duration: 400.ms),
                  const SizedBox(height: 20),

                  // ── Portfolio card ──────────────────────────
                  _PortfolioCard(d: d).animate().fadeIn(delay: 300.ms, duration: 400.ms).slideY(begin: 0.1),
                  const SizedBox(height: 16),

                  // ── Future value ────────────────────────────
                  _FutureValueCard(d: d).animate().fadeIn(delay: 400.ms, duration: 400.ms).slideY(begin: 0.1),
                  const SizedBox(height: 16),

                  // ── Mini leaderboard ────────────────────────
                  _MiniLeaderboard(d: d).animate().fadeIn(delay: 500.ms, duration: 400.ms),
                  const SizedBox(height: 16),

                  // ── Activity feed ───────────────────────────
                  _ActivityFeed(events: d.recentEvents).animate().fadeIn(delay: 600.ms, duration: 400.ms),
                  const SizedBox(height: 32),
                ])),
              ),
            ],
          ),
        ),
      ),
    );
  }
}

// ═══════════════════════════════════════════════════════
// Score Hero — drip ring + tier + streak
// ═══════════════════════════════════════════════════════
class _ScoreHero extends StatelessWidget {
  final DashboardData d;
  const _ScoreHero({required this.d});

  @override
  Widget build(BuildContext context) {
    return GlassCard(
      glowColor: AppColors.tierColor(d.tier),
      child: Column(children: [
        Row(children: [
          if (d.league != null) LeagueBadge(league: d.league!),
          const Spacer(),
          StreakBadge(streak: d.currentStreak),
        ]),
        const SizedBox(height: 16),
        DripScoreRing(score: d.dripScore, size: 130),
        const SizedBox(height: 12),
        TierBadge(tier: d.tier, large: true),
        const SizedBox(height: 6),
        Text('"${Fmt.tierVibe(d.tier)}"', style: AppTypography.bodySmall.copyWith(fontStyle: FontStyle.italic, color: AppColors.textTertiary)),
      ]),
    );
  }
}

// ═══════════════════════════════════════════════════════
// Vault Card
// ═══════════════════════════════════════════════════════
class _VaultCard extends StatelessWidget {
  final DashboardData d;
  const _VaultCard({required this.d});

  @override
  Widget build(BuildContext context) {
    return GlassCard(
      glowColor: AppColors.success,
      child: Column(crossAxisAlignment: CrossAxisAlignment.start, children: [
        Row(children: [
          Text('Vault', style: AppTypography.label.copyWith(letterSpacing: 1.2)),
          const Spacer(),
          Container(
            padding: const EdgeInsets.symmetric(horizontal: 8, vertical: 3),
            decoration: BoxDecoration(borderRadius: BorderRadius.circular(999), color: AppColors.success.withOpacity(0.12)),
            child: Text('${d.saveCountCurrentCycle} saves', style: AppTypography.pill.copyWith(color: AppColors.success)),
          ),
        ]),
        const SizedBox(height: 10),
        Text(Fmt.inr(d.vaultBalance), style: AppTypography.numLarge),
        const SizedBox(height: 4),
        Text('Lifetime: ${Fmt.inr(d.totalSavedLifetime)}', style: AppTypography.bodySmall),
      ]),
    );
  }
}

// ═══════════════════════════════════════════════════════
// Quick Actions
// ═══════════════════════════════════════════════════════
class _QuickActions extends StatelessWidget {
  final DashboardData d;
  const _QuickActions({required this.d});

  @override
  Widget build(BuildContext context) {
    return SingleChildScrollView(
      scrollDirection: Axis.horizontal,
      child: Row(children: [
        _ActionChip(icon: Icons.savings, label: 'Save', color: AppColors.success, onTap: () => _openSheet(context, const SaveSheet())),
        _ActionChip(icon: Icons.sync_rounded, label: 'Roundup', color: AppColors.cyan, onTap: () => _openSheet(context, const RoundupSheet())),
        _ActionChip(icon: Icons.trending_up, label: 'Invest', color: AppColors.purple, onTap: () => GoRouter.of(context).go('/invest')),
        _ActionChip(icon: Icons.auto_awesome, label: 'Ask AI', color: AppColors.violet, onTap: () => _openSheet(context, const AiSuggestionSheet())),
        _ActionChip(icon: Icons.leaderboard, label: 'Ranks', color: AppColors.warning, onTap: () => GoRouter.of(context).push('/leaderboard')),
        _ActionChip(icon: Icons.output_rounded, label: 'Withdraw', color: AppColors.danger, onTap: () => _openSheet(context, const WithdrawSheet())),
      ]),
    );
  }

  void _openSheet(BuildContext ctx, Widget sheet) {
    showModalBottomSheet(context: ctx, isScrollControlled: true, backgroundColor: Colors.transparent, builder: (_) => sheet);
  }
}

class _ActionChip extends StatelessWidget {
  final IconData icon; final String label; final Color color; final VoidCallback onTap;
  const _ActionChip({required this.icon, required this.label, required this.color, required this.onTap});

  @override
  Widget build(BuildContext context) {
    return Padding(
      padding: const EdgeInsets.only(right: 12),
      child: GestureDetector(
        onTap: onTap,
        child: Column(mainAxisSize: MainAxisSize.min, children: [
          Container(
            width: 52, height: 52,
            decoration: BoxDecoration(borderRadius: BorderRadius.circular(16), color: color.withOpacity(0.12), border: Border.all(color: color.withOpacity(0.2))),
            child: Icon(icon, color: color, size: 24),
          ),
          const SizedBox(height: 6),
          Text(label, style: AppTypography.pill.copyWith(color: AppColors.textSecondary)),
        ]),
      ),
    );
  }
}

// ═══════════════════════════════════════════════════════
// Portfolio Card
// ═══════════════════════════════════════════════════════
class _PortfolioCard extends StatelessWidget {
  final DashboardData d;
  const _PortfolioCard({required this.d});

  @override
  Widget build(BuildContext context) {
    final returnsColor = d.portfolioReturnsPct >= 0 ? AppColors.success : AppColors.danger;
    return GlassCard(
      child: Column(crossAxisAlignment: CrossAxisAlignment.start, children: [
        Text('PORTFOLIO', style: AppTypography.label.copyWith(letterSpacing: 1.2)),
        const SizedBox(height: 10),
        Row(children: [
          Expanded(child: Column(crossAxisAlignment: CrossAxisAlignment.start, children: [
            Text('Invested', style: AppTypography.bodySmall),
            Text(Fmt.inr(d.totalInvested), style: AppTypography.numSmall),
          ])),
          Expanded(child: Column(crossAxisAlignment: CrossAxisAlignment.start, children: [
            Text('Current', style: AppTypography.bodySmall),
            Text(Fmt.inr(d.portfolioCurrentValue), style: AppTypography.numSmall),
          ])),
          Container(
            padding: const EdgeInsets.symmetric(horizontal: 10, vertical: 6),
            decoration: BoxDecoration(borderRadius: BorderRadius.circular(999), color: returnsColor.withOpacity(0.12)),
            child: Text(Fmt.pct(d.portfolioReturnsPct), style: AppTypography.pill.copyWith(color: returnsColor)),
          ),
        ]),
      ]),
    );
  }
}

// ═══════════════════════════════════════════════════════
// Future Value Card
// ═══════════════════════════════════════════════════════
class _FutureValueCard extends StatelessWidget {
  final DashboardData d;
  const _FutureValueCard({required this.d});

  @override
  Widget build(BuildContext context) {
    return GlassCard(
      glowColor: AppColors.violet,
      child: Column(crossAxisAlignment: CrossAxisAlignment.start, children: [
        Row(children: [
          const Icon(Icons.rocket_launch_rounded, color: AppColors.violet, size: 20),
          const SizedBox(width: 8),
          Text('FUTURE VALUE', style: AppTypography.label.copyWith(letterSpacing: 1.2)),
        ]),
        const SizedBox(height: 10),
        Text(Fmt.compact(d.futureValueEstimate), style: AppTypography.numMedium.copyWith(color: AppColors.violet)),
        const SizedBox(height: 4),
        Text('Projected value at 60 if you keep this up', style: AppTypography.bodySmall),
        const SizedBox(height: 6),
        Text('"Your future self noticed." 👀', style: AppTypography.bodySmall.copyWith(fontStyle: FontStyle.italic, color: AppColors.textTertiary)),
      ]),
    );
  }
}

// ═══════════════════════════════════════════════════════
// Mini Leaderboard
// ═══════════════════════════════════════════════════════
class _MiniLeaderboard extends StatelessWidget {
  final DashboardData d;
  const _MiniLeaderboard({required this.d});

  @override
  Widget build(BuildContext context) {
    if (d.leaderboardPreview.isEmpty) return const SizedBox.shrink();
    return GlassCard(
      child: Column(crossAxisAlignment: CrossAxisAlignment.start, children: [
        Row(children: [
          Text('LEADERBOARD', style: AppTypography.label.copyWith(letterSpacing: 1.2)),
          const Spacer(),
          GestureDetector(
            onTap: () => context.push('/leaderboard'),
            child: Text('See all →', style: AppTypography.bodySmall.copyWith(color: AppColors.purple)),
          ),
        ]),
        const SizedBox(height: 12),
        ...d.leaderboardPreview.map((e) => Padding(
          padding: const EdgeInsets.only(bottom: 8),
          child: Row(children: [
            SizedBox(width: 28, child: Text('#${e.rank}', style: AppTypography.bodyMedium.copyWith(fontWeight: FontWeight.w700, color: e.rank <= 3 ? AppColors.warning : AppColors.textSecondary))),
            const SizedBox(width: 8),
            Expanded(child: Text(e.displayName, style: AppTypography.bodyMedium.copyWith(color: e.isCurrentUser ? AppColors.purple : AppColors.textPrimary, fontWeight: e.isCurrentUser ? FontWeight.w600 : FontWeight.w400))),
            Text(e.compositeScore.toStringAsFixed(1), style: AppTypography.numSmall.copyWith(fontSize: 14)),
          ]),
        )),
      ]),
    );
  }
}

// ═══════════════════════════════════════════════════════
// Activity Feed
// ═══════════════════════════════════════════════════════
class _ActivityFeed extends StatelessWidget {
  final List<Map<String, dynamic>> events;
  const _ActivityFeed({required this.events});

  @override
  Widget build(BuildContext context) {
    if (events.isEmpty) return const SizedBox.shrink();
    return Column(crossAxisAlignment: CrossAxisAlignment.start, children: [
      Text('RECENT', style: AppTypography.label.copyWith(letterSpacing: 1.2)),
      const SizedBox(height: 10),
      ...events.map((e) {
        final event = e['event'] ?? '';
        final delta = e['delta'] ?? 0;
        final icon = _eventIcon(event);
        final color = delta >= 0 ? AppColors.success : AppColors.danger;
        return Padding(
          padding: const EdgeInsets.only(bottom: 8),
          child: Row(children: [
            Text(icon, style: const TextStyle(fontSize: 18)),
            const SizedBox(width: 10),
            Expanded(child: Text(_eventLabel(event), style: AppTypography.bodySmall.copyWith(color: AppColors.textPrimary))),
            Text('${delta >= 0 ? '+' : ''}$delta', style: AppTypography.pill.copyWith(color: color)),
          ]),
        );
      }),
    ]);
  }

  String _eventIcon(String e) => switch (e) { 'save' => '💰', 'roundup' => '🔄', 'invest' => '📈', 'withdraw' => '💸', 'streak_break' => '💔', 'redemption' => '🔥', _ => '⚡' };
  String _eventLabel(String e) => switch (e) { 'save' => 'Manual save', 'roundup' => 'Round-up saved', 'invest' => 'Invested', 'withdraw' => 'Withdrawal', 'streak_break' => 'Streak broken', 'redemption' => 'Redemption!', _ => e };
}

// ═══════════════════════════════════════════════════════
// Villain / Redemption banners
// ═══════════════════════════════════════════════════════
class _VillainBanner extends StatelessWidget {
  @override
  Widget build(BuildContext context) {
    return Container(
      margin: const EdgeInsets.only(bottom: 16),
      padding: const EdgeInsets.all(16),
      decoration: BoxDecoration(borderRadius: BorderRadius.circular(16), color: AppColors.danger.withOpacity(0.1), border: Border.all(color: AppColors.danger.withOpacity(0.2))),
      child: Row(children: [
        const Text('😈', style: TextStyle(fontSize: 24)),
        const SizedBox(width: 12),
        Expanded(child: Column(crossAxisAlignment: CrossAxisAlignment.start, children: [
          Text('The villain arc has begun.', style: AppTypography.bodyMedium.copyWith(color: AppColors.danger, fontWeight: FontWeight.w600)),
          Text('Save for 7 days straight to redeem yourself.', style: AppTypography.bodySmall),
        ])),
      ]),
    );
  }
}

class _RedemptionBanner extends StatelessWidget {
  @override
  Widget build(BuildContext context) {
    return Container(
      margin: const EdgeInsets.only(bottom: 16),
      padding: const EdgeInsets.all(16),
      decoration: BoxDecoration(borderRadius: BorderRadius.circular(16), color: AppColors.success.withOpacity(0.1), border: Border.all(color: AppColors.success.withOpacity(0.2))),
      child: Row(children: [
        const Text('🔥', style: TextStyle(fontSize: 24)),
        const SizedBox(width: 12),
        Expanded(child: Column(crossAxisAlignment: CrossAxisAlignment.start, children: [
          Text('You came back. Respect.', style: AppTypography.bodyMedium.copyWith(color: AppColors.success, fontWeight: FontWeight.w600)),
          Text('Villain arc cleared. Keep building.', style: AppTypography.bodySmall),
        ])),
      ]),
    );
  }
}
