import 'package:flutter/material.dart';
import 'package:tbena/sidebar.dart';

import '../models/terrain.dart';   // ← pour passer les params au drawer (même si pas utilisés ici)

class Store {
  final String name;
  final String address;
  final String description;
  final double distance; // en km
  final int productsCount;

  const Store({
    required this.name,
    required this.address,
    required this.description,
    required this.distance,
    required this.productsCount,
  });
}

class StoresListScreen extends StatelessWidget {
  final int clientId;
  final String clientName;
  final List<Terrain> terrains;

  const StoresListScreen({
    super.key,
    required this.clientId,
    required this.clientName,
    required this.terrains,
  });

  // Données statiques (mock) pour tester l'affichage
  static final List<Store> _mockStores = [
    Store(
      name: "AgriShop Tunis",
      address: "Rue de la République, Tunis",
      description: "Semences bio, engrais naturels et outils de jardinage",
      distance: 2.4,
      productsCount: 128,
    ),
    Store(
      name: "Jardin du Nord",
      address: "Avenue Habib Bourguiba, Ariana",
      description: "Spécialisé en irrigation goutte-à-goutte et serres",
      distance: 7.1,
      productsCount: 89,
    ),
    Store(
      name: "Ferme Verte Ben Arous",
      address: "Zone Industrielle, Ben Arous",
      description: "Pesticides écologiques et plants maraîchers",
      distance: 12.8,
      productsCount: 210,
    ),
    Store(
      name: "Coopérative Agricole",
      address: "Route de Zaghouan, La Marsa",
      description: "Produits locaux et semences certifiées",
      distance: 18.5,
      productsCount: 65,
    ),
  ];

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      appBar: AppBar(
        title: const Text('Magasins agricoles'),
        backgroundColor: Colors.green[700],
        foregroundColor: Colors.white,
      ),

      // Le drawer avec les données du client
      drawer: MyDrawer(
        clientId: clientId,
        clientName: clientName,
        terrains: terrains,
      ),

      body: ListView.builder(
        padding: const EdgeInsets.all(16),
        itemCount: _mockStores.length,
        itemBuilder: (context, index) {
          final store = _mockStores[index];
          return Card(
            elevation: 4,
            margin: const EdgeInsets.only(bottom: 12),
            shape: RoundedRectangleBorder(borderRadius: BorderRadius.circular(16)),
            child: ListTile(
              contentPadding: const EdgeInsets.all(16),
              leading: Container(
                width: 60,
                height: 60,
                decoration: BoxDecoration(
                  color: Colors.green[50],
                  borderRadius: BorderRadius.circular(12),
                ),
                child: const Icon(
                  Icons.storefront,
                  size: 36,
                  color: Colors.green,
                ),
              ),
              title: Text(
                store.name,
                style: const TextStyle(
                  fontWeight: FontWeight.bold,
                  fontSize: 18,
                ),
              ),
              subtitle: Column(
                crossAxisAlignment: CrossAxisAlignment.start,
                children: [
                  const SizedBox(height: 4),
                  Text(
                    store.address,
                    style: TextStyle(color: Colors.grey[700]),
                  ),
                  Text(
                    "${store.distance.toStringAsFixed(1)} km • ${store.productsCount} produits",
                    style: TextStyle(color: Colors.grey[600]),
                  ),
                  const SizedBox(height: 4),
                  Text(
                    store.description,
                    maxLines: 2,
                    overflow: TextOverflow.ellipsis,
                    style: const TextStyle(fontSize: 14),
                  ),
                ],
              ),
              trailing: const Icon(Icons.arrow_forward_ios, size: 20),
              onTap: () {
                // Pour l'instant : juste un feedback
                ScaffoldMessenger.of(context).showSnackBar(
                  SnackBar(content: Text('Ouverture de ${store.name}... (à implémenter)')),
                );
                // Plus tard : Navigator.push vers DetailStoreScreen(store: store)
              },
            ),
          );
        },
      ),

      // Bouton flottant optionnel (ex: actualiser ou filtrer)
      floatingActionButton: FloatingActionButton(
        backgroundColor: Colors.green[700],
        child: const Icon(Icons.filter_list),
        onPressed: () {
          ScaffoldMessenger.of(context).showSnackBar(
            const SnackBar(content: Text('Filtres à venir...')),
          );
        },
      ),
    );
  }
}