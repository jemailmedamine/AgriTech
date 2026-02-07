// lib/models/terrain.dart
class Terrain {
  final int idTerrain;
  final String name;
  final String description;
  final double surface;
  final double lat;
  final double longi;

  Terrain({
    required this.idTerrain,
    required this.name,
    required this.description,
    required this.surface,
    required this.lat,
    required this.longi,
  });

  factory Terrain.fromJson(Map<String, dynamic> json) {
    return Terrain(
      idTerrain: json['idTerrain'] as int,
      name: json['name'] as String,
      description: json['description'] as String? ?? "Aucune description",
      surface: (json['surface'] as num).toDouble(),
      lat: (json['lat'] as num).toDouble(),
      longi: (json['longi'] as num).toDouble(),
    );
  }
}