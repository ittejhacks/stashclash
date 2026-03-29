class DashboardData {
  final String displayName;
  final String? league;
  final String tier;
  final int dripScore;
  final double vaultBalance;
  final double totalSavedLifetime;
  final int saveCountCurrentCycle;
  final int currentStreak;
  final int longestStreak;
  final int totalSaveDays;
  final bool villainArc;
  final bool redemptionActive;
  final double futureValueEstimate;
  final List<MiniLbEntry> leaderboardPreview;
  final double totalInvested;
  final double portfolioCurrentValue;
  final double portfolioReturnsPct;
  final List<Map<String, dynamic>> recentEvents;

  DashboardData({
    required this.displayName,
    this.league,
    required this.tier,
    required this.dripScore,
    required this.vaultBalance,
    required this.totalSavedLifetime,
    required this.saveCountCurrentCycle,
    required this.currentStreak,
    required this.longestStreak,
    required this.totalSaveDays,
    required this.villainArc,
    required this.redemptionActive,
    required this.futureValueEstimate,
    required this.leaderboardPreview,
    required this.totalInvested,
    required this.portfolioCurrentValue,
    required this.portfolioReturnsPct,
    required this.recentEvents,
  });

  factory DashboardData.fromJson(Map<String, dynamic> j) => DashboardData(
        displayName: j['display_name'] ?? '',
        league: j['league'],
        tier: j['tier'] ?? 'broke_era',
        dripScore: j['drip_score'] ?? 0,
        vaultBalance: (j['vault_balance'] ?? 0).toDouble(),
        totalSavedLifetime: (j['total_saved_lifetime'] ?? 0).toDouble(),
        saveCountCurrentCycle: j['save_count_current_cycle'] ?? 0,
        currentStreak: j['streak']?['current_streak'] ?? 0,
        longestStreak: j['streak']?['longest_streak'] ?? 0,
        totalSaveDays: j['streak']?['total_save_days'] ?? 0,
        villainArc: j['villain_arc'] ?? false,
        redemptionActive: j['redemption_active'] ?? false,
        futureValueEstimate: (j['future_value_estimate'] ?? 0).toDouble(),
        leaderboardPreview: (j['leaderboard_preview'] as List? ?? [])
            .map((e) => MiniLbEntry.fromJson(e))
            .toList(),
        totalInvested: (j['total_invested'] ?? 0).toDouble(),
        portfolioCurrentValue: (j['portfolio_current_value'] ?? 0).toDouble(),
        portfolioReturnsPct: (j['portfolio_returns_pct'] ?? 0).toDouble(),
        recentEvents: (j['recent_events'] as List? ?? [])
            .map((e) => Map<String, dynamic>.from(e))
            .toList(),
      );
}

class MiniLbEntry {
  final int rank;
  final String displayName;
  final double compositeScore;
  final bool isCurrentUser;

  MiniLbEntry({
    required this.rank,
    required this.displayName,
    required this.compositeScore,
    this.isCurrentUser = false,
  });

  factory MiniLbEntry.fromJson(Map<String, dynamic> j) => MiniLbEntry(
        rank: j['rank'] ?? 0,
        displayName: j['display_name'] ?? '',
        compositeScore: (j['composite_score'] ?? 0).toDouble(),
        isCurrentUser: j['is_current_user'] ?? false,
      );
}

class FundModel {
  final String id;
  final String name;
  final String category;
  final String riskLevel;
  final double nav;
  final double return1y;
  final double return3y;
  final String description;

  FundModel({
    required this.id,
    required this.name,
    required this.category,
    required this.riskLevel,
    required this.nav,
    required this.return1y,
    required this.return3y,
    required this.description,
  });

  factory FundModel.fromJson(Map<String, dynamic> j) => FundModel(
        id: j['id'] ?? '',
        name: j['name'] ?? '',
        category: j['category'] ?? '',
        riskLevel: j['risk_level'] ?? '',
        nav: (j['simulated_nav'] ?? 0).toDouble(),
        return1y: (j['simulated_1y_return'] ?? 0).toDouble(),
        return3y: (j['simulated_3y_return'] ?? 0).toDouble(),
        description: j['description'] ?? '',
      );
}

class AiRecommendation {
  final String fundId;
  final String fundName;
  final double allocationPct;
  final String reason;

  AiRecommendation({required this.fundId, required this.fundName, required this.allocationPct, required this.reason});

  factory AiRecommendation.fromJson(Map<String, dynamic> j) => AiRecommendation(
        fundId: j['fund_id'] ?? '',
        fundName: j['fund_name'] ?? '',
        allocationPct: (j['allocation_pct'] ?? 0).toDouble(),
        reason: j['reason'] ?? '',
      );
}

class LeaderboardEntry {
  final String displayName;
  final String? avatarUrl;
  final String tier;
  final double compositeScore;
  final int rank;
  final bool isCurrentUser;

  LeaderboardEntry({
    required this.displayName,
    this.avatarUrl,
    required this.tier,
    required this.compositeScore,
    required this.rank,
    this.isCurrentUser = false,
  });

  factory LeaderboardEntry.fromJson(Map<String, dynamic> j) => LeaderboardEntry(
        displayName: j['display_name'] ?? '',
        avatarUrl: j['avatar_url'],
        tier: j['tier'] ?? 'broke_era',
        compositeScore: (j['composite_score'] ?? 0).toDouble(),
        rank: j['rank'] ?? 0,
        isCurrentUser: j['is_current_user'] ?? false,
      );
}
