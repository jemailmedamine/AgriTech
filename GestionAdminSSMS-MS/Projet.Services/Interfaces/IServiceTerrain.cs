using Projet.Entities;
using System;
using System.Collections.Generic;
using System.Linq;
using System.Text;
using System.Threading.Tasks;


namespace Projet.Services.Interfaces
{
    public interface IServiceTerrain : IService<Terrain>
    {
        // Ta nouvelle méthode
        IEnumerable<Terrain> GetByClientId(long clientId);
        // Ou en async si tu préfères
        Task<IEnumerable<Terrain>> GetByClientIdAsync(long clientId);
    }
}
