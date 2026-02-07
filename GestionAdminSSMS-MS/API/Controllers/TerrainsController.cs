using Microsoft.AspNetCore.Http;
using Microsoft.AspNetCore.Mvc;
using Microsoft.EntityFrameworkCore;
using Projet.Context;
using Projet.Entities;
using Projet.Services.Interfaces;
using System;
using System.Collections.Generic;
using System.Linq;
using System.Threading.Tasks;

namespace API.Controllers
{
    [Route("api/[controller]")]
    [ApiController]
    public class TerrainsController : ControllerBase
    {
        private readonly IServiceTerrain _terrainService;

        public TerrainsController(IServiceTerrain terrainService)
        {
            _terrainService = terrainService;
        }

        // GET: api/Terrains
        [HttpGet]
        public ActionResult<IEnumerable<Terrain>> GetTerrains()
        {
            return Ok(_terrainService.GetAll());
        }

        // GET: api/Terrains/5
        [HttpGet("{id}")]
        public ActionResult<Terrain> GetTerrain(long id)
        {
            var terrain = _terrainService.GetById(id);

            if (terrain == null)
                return NotFound();

            return Ok(terrain);
        }

        // POST: api/Terrains
        [HttpPost]
        public ActionResult<Terrain> PostTerrain(Terrain terrain)
        {
            _terrainService.Add(terrain);
            _terrainService.Commit();

            return CreatedAtAction(nameof(GetTerrain), new { id = terrain.IdTerrain }, terrain);
        }

        // PUT: api/Terrains/5
        [HttpPut("{id}")]
        public IActionResult PutTerrain(long id, Terrain terrain)
        {
            if (id != terrain.IdTerrain)
                return BadRequest("Id mismatch");

            _terrainService.Update(terrain);
            _terrainService.Commit();

            return NoContent();
        }

        // DELETE: api/Terrains/5
        [HttpDelete("{id}")]
        public IActionResult DeleteTerrain(long id)
        {
            var terrain = _terrainService.GetById(id);

            if (terrain == null)
                return NotFound();

            _terrainService.Delete(terrain);
            _terrainService.Commit();

            return NoContent();
        }



        [HttpGet("client/{clientId}")]
        public ActionResult<IEnumerable<Terrain>> GetTerrainsByClient(long clientId)
        {
            var terrains = _terrainService.GetByClientId(clientId);
            return Ok(terrains);
        }

        // Ou version async (mieux pour les performances)
        [HttpGet("client/{clientId}/async")]
        public async Task<ActionResult<IEnumerable<Terrain>>> GetTerrainsByClientAsync(long clientId)
        {
            var terrains = await _terrainService.GetByClientIdAsync(clientId);
            return Ok(terrains);
        }
    }
}
