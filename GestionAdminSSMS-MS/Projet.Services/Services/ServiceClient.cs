
using Microsoft.EntityFrameworkCore;
using Projet.Context;
using Projet.Entities;
using Projet.Services.Interfaces;

using System;
using System.Collections.Generic;
using System.ComponentModel.DataAnnotations;
using System.Linq;
using System.Text;
using System.Threading.Tasks;

namespace Projet.Services.Services
{
    public class ServiceClient : Service<Client>, IServiceClient
    {

        public ServiceClient(IUnitOfWork unitOfWork) : base(unitOfWork)
        {

        }
        public async Task<Client> AuthenticateAsync(string login, string password)
        {
            if (string.IsNullOrWhiteSpace(login) || string.IsNullOrWhiteSpace(password))
                return null;

            // Utilise le _repository déjà disponible dans la classe de base
            var client = await _repository.GetQueryable()
                .FirstOrDefaultAsync(c => c.Login == login);

            // Client pas trouvé → on retourne null (pas de détail pour sécurité)
            if (client == null)
                return null;

            // Comparaison en clair (temporaire – à changer plus tard !)
            if (client.Pass != password)
                return null;

            // Optionnel : on ne renvoie jamais le mot de passe
            client.Pass = null;

            return client;
        }

        // Méthode helper pour vérifier le mot de passe
        //private bool VerifyPassword(string password, string hashedPassword)
        //{
        //    // Si tu utilises BCrypt (recommandé)
        //    return BCrypt.Net.BCrypt.Verify(password, hashedPassword);

        //    // Si tu as utilisé un autre hash (ex: HMACSHA256), adapte ici
        //}



    }
}
