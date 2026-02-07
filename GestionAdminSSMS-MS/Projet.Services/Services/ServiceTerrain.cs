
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
    public class ServiceTerrain : Service<Terrain>, IServiceTerrain
    {
        public ServiceTerrain(IUnitOfWork unitOfWork) : base(unitOfWork)
        {

        }

        public IEnumerable<Terrain> GetByClientId(long clientId)
        {
            return _repository.GetMany(t => t.ClientId == clientId);
        }

        // Version async (recommandée)
        public async Task<IEnumerable<Terrain>> GetByClientIdAsync(long clientId)
        {
            return await _repository.GetQueryable()
                .Where(t => t.ClientId == clientId)
                .ToListAsync();
        }


    }
}
