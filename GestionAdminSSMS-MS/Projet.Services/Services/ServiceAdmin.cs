
using Microsoft.EntityFrameworkCore;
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
    public class ServiceAdmin : Service<Admin>, IServiceAdmin
    {
        public ServiceAdmin(IUnitOfWork unitOfWork) : base(unitOfWork)
        {

        }
        public async Task<Admin> AuthenticateAsync(string login, string password)
        {
            if (string.IsNullOrWhiteSpace(login) || string.IsNullOrWhiteSpace(password))
                return null;

            // Utilise le _repository déjà disponible dans la classe de base
            var admin = await _repository.GetQueryable()
                .FirstOrDefaultAsync(c => c.Login == login);

            // Admin pas trouvé → on retourne null (pas de détail pour sécurité)
            if (admin == null)
                return null;

            // Comparaison en clair (temporaire – à changer plus tard !)
            if (admin.Password != password)
                return null;

            // Optionnel : on ne renvoie jamais le mot de passe
            admin.Password = null;

            return admin;
        }




    }
}
