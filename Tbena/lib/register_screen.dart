// lib/register_screen.dart
import 'package:flutter/material.dart';
import 'package:http/http.dart' as http;
import 'dart:convert';

class RegisterScreen extends StatefulWidget {
  const RegisterScreen({super.key});

  @override
  State<RegisterScreen> createState() => _RegisterScreenState();
}

class _RegisterScreenState extends State<RegisterScreen> {
  final _formKey = GlobalKey<FormState>();

  // Tous les contrôleurs
  final _nomController = TextEditingController();
  final _prenomController = TextEditingController();
  final _telController = TextEditingController();
  final _adresseController = TextEditingController();
  final _loginController = TextEditingController();
  final _passwordController = TextEditingController();
  final _confirmPasswordController = TextEditingController();
  final _refController = TextEditingController(); // Nouveau champ référence

  bool _obscurePassword = true;
  bool _obscureConfirm = true;
  bool _isLoading = false;

  // FONCTION D'INSCRIPTION
  Future<bool> registerUser() async {
    const url = 'http://192.168.1.157:8760/gestion_admin/api/Clients'; // Change l'IP si besoin http://192.168.1.157:5138/api/Clients

    final body = {
      "idClient": 0,
      "refUnique": _refController.text.trim().isEmpty
          ? "AGR_${DateTime.now().millisecondsSinceEpoch}" // Généré auto si vide
          : _refController.text.trim().toUpperCase(),
      "tel": _telController.text.trim(),
      "nom": _nomController.text.trim(),
      "prenom": _prenomController.text.trim(),
      "login": _loginController.text.trim(),
      "pass": _passwordController.text,
      "statutClient": 0,
      "adressLocale": _adresseController.text.trim(),
    };

    try {
      setState(() => _isLoading = true);

      final response = await http.post(
        Uri.parse(url),
        headers: {'Content-Type': 'application/json'},
        body: jsonEncode(body),
      ).timeout(const Duration(seconds: 15));

      print('Status: ${response.statusCode}');
      print('Response: ${response.body}');

      return response.statusCode == 200 || response.statusCode == 201;
    } catch (e) {
      print('Erreur réseau: $e');
      return false;
    } finally {
      if (mounted) setState(() => _isLoading = false);
    }
  }

  @override
  void dispose() {
    _nomController.dispose();
    _prenomController.dispose();
    _telController.dispose();
    _adresseController.dispose();
    _loginController.dispose();
    _passwordController.dispose();
    _confirmPasswordController.dispose();
    _refController.dispose();
    super.dispose();
  }

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      appBar: AppBar(
        title: const Text("Créer un compte"),
        backgroundColor: Colors.green[700],
        foregroundColor: Colors.white,
      ),
      body: SingleChildScrollView(
          padding: const EdgeInsets.all(20),
          child: Form(
              key: _formKey,
              child: Column(
                  children: [
                  const Icon(Icons.agriculture, size: 90, color: Colors.green),
              const SizedBox(height: 16),
              const Text(
                "Inscription Agriculteur",
                style: TextStyle(fontSize: 22, fontWeight: FontWeight.bold, color: Colors.green),
              ),
              const SizedBox(height: 30),

              // Nom & Prénom
              Row(
                children: [
                  Expanded(
                    child: TextFormField(
                      controller: _nomController,
                      decoration: const InputDecoration(
                        labelText: "Nom",
                        prefixIcon: Icon(Icons.person),
                        border: OutlineInputBorder(borderRadius: BorderRadius.all(Radius.circular(12))),
                      ),
                      validator: (v) => v!.trim().isEmpty ? "Obligatoire" : null,
                    ),
                  ),
                  const SizedBox(width: 12),
                  Expanded(
                    child: TextFormField(
                      controller: _prenomController,
                      decoration: const InputDecoration(
                        labelText: "Prénom",
                        prefixIcon: Icon(Icons.person_outline),
                        border: OutlineInputBorder(borderRadius: BorderRadius.all(Radius.circular(12))),
                      ),
                      validator: (v) => v!.trim().isEmpty ? "Obligatoire" : null,
                    ),
                  ),
                ],
              ),
              const SizedBox(height: 16),

              // Champ Référence (nouveau)
              TextFormField(
                controller: _refController,
                decoration: const InputDecoration(
                  labelText: "Référence / Code parrain (facultatif)",
                  hintText: "Ex: COOP2025, PARRAIN123",
                  prefixIcon: Icon(Icons.card_membership, color: Colors.green),
                  border: OutlineInputBorder(borderRadius: BorderRadius.all(Radius.circular(12))),
                ),
              ),
              const SizedBox(height: 16),

              // Téléphone
              TextFormField(
                controller: _telController,
                keyboardType: TextInputType.phone,
                decoration: const InputDecoration(
                  labelText: "Téléphone",
                  prefixIcon: Icon(Icons.phone),
                  border: OutlineInputBorder(borderRadius: BorderRadius.all(Radius.circular(12))),
                ),
                validator: (v) => v!.length < 8 ? "Numéro invalide" : null,
              ),
              const SizedBox(height: 16),

              // Adresse
              TextFormField(
                controller: _adresseController,
                decoration: const InputDecoration(
                  labelText: "Village / Quartier / Région",
                  prefixIcon: Icon(Icons.location_on),
                  border: OutlineInputBorder(borderRadius: BorderRadius.all(Radius.circular(12))),
                ),
                validator: (v) => v!.trim().isEmpty ? "Obligatoire" : null,
              ),
              const SizedBox(height: 16),

              // Login
              TextFormField(
                controller: _loginController,
                decoration: const InputDecoration(
                  labelText: "Login",
                  prefixIcon: Icon(Icons.account_circle),
                  border: OutlineInputBorder(borderRadius: BorderRadius.all(Radius.circular(12))),
                ),
                validator: (v) => v!.trim().isEmpty ? "Obligatoire" : null,
              ),
              const SizedBox(height: 16),

              // Mot de passe
              TextFormField(
                controller: _passwordController,
                obscureText: _obscurePassword,
                decoration: InputDecoration(
                  labelText: "Mot de passe",
                  prefixIcon: const Icon(Icons.lock),
                  suffixIcon: IconButton(
                    icon: Icon(_obscurePassword ? Icons.visibility_off : Icons.visibility),
                    onPressed: () => setState(() => _obscurePassword = !_obscurePassword),
                  ),
                  border: const OutlineInputBorder(borderRadius: BorderRadius.all(Radius.circular(12))),
                ),
                validator: (v) => v!.length < 6 ? "Minimum 6 caractères" : null,
              ),
              const SizedBox(height: 16),

              // Confirmer mot de passe
              TextFormField(
                controller: _confirmPasswordController,
                obscureText: _obscureConfirm,
                decoration: InputDecoration(
                  labelText: "Confirmer le mot de passe",
                  prefixIcon: const Icon(Icons.lock_outline),
                  suffixIcon: IconButton(
                    icon: Icon(_obscureConfirm ? Icons.visibility_off : Icons.visibility),
                    onPressed: () => setState(() => _obscureConfirm = !_obscureConfirm),
                  ),
                  border: const OutlineInputBorder(borderRadius: BorderRadius.all(Radius.circular(12))),
                ),
                validator: (v) => v != _passwordController.text ? "Les mots de passe ne correspondent pas" : null,
              ),
              const SizedBox(height: 30),

              // Bouton S'inscrire
              SizedBox(
                width: double.infinity,
                height: 55,
                child: ElevatedButton(
                  onPressed: _isLoading ? null : () async {
                    if (_formKey.currentState!.validate()) {
                      final success = await registerUser();

                      if (success) {
                        ScaffoldMessenger.of(context).showSnackBar(
                          const SnackBar(
                            content: Text("Inscription réussie ! Vous pouvez vous connecter"),
                            backgroundColor: Colors.green,
                          ),
                        );
                        Navigator.pop(context); // Retour au login
                      } else {
                        ScaffoldMessenger.of(context).showSnackBar(
                          const SnackBar(
                            content: Text("Échec de l'inscription. Vérifiez vos données ou la connexion"),
                            backgroundColor: Colors.red,
                          ),
                        );
                      }
                    }
                  },
                  style: ElevatedButton.styleFrom(
                    backgroundColor: Colors.green[700],
                    shape: RoundedRectangleBorder(borderRadius: BorderRadius.circular(12)),
                  ),
                  child: _isLoading
                      ? const CircularProgressIndicator(color: Colors.white)
                      : const Text("S'inscrire", style: TextStyle(fontSize: 18, color: Colors.white)),
                ),
              ),

              const SizedBox(height: 16),
              TextButton(
              onPressed: () => Navigator.pop(context),
      child: const Text("Déjà un compte ? Se connecter"),
    ),
    ],
    ),
    ),
    ),
    );
  }
}