using Microsoft.AspNetCore.Http;
using Microsoft.AspNetCore.Mvc;
using Microsoft.EntityFrameworkCore;
using Project.DTO;
using Projet.Context;
using Projet.Entities;
using Projet.Enums;
using Projet.Services.Interfaces;
using System;
using System.Collections.Generic;
using System.Linq;
using System.Threading.Tasks;

namespace API.Controllers
{
    [Route("api/[controller]")]
    [ApiController]
    public class ClientsController : ControllerBase
    {
        private readonly IServiceClient _clientService;

        public ClientsController(IServiceClient clientService)
        {
            _clientService = clientService;
        }

        // GET: api/Clients
        [HttpGet]
        public ActionResult<IEnumerable<Client>> GetClients()
        {
            return Ok(_clientService.GetAll());
        }

        // GET: api/Clients/5
        [HttpGet("{id}")]
        public ActionResult<Client> GetClient(long id)
        {
            var client = _clientService.GetById(id);

            if (client == null)
                return NotFound();

            return Ok(client);
        }

        // POST: api/Clients
        [HttpPost]
        public ActionResult<Client> PostClient(Client client)
        {
            _clientService.Add(client);
            _clientService.Commit();

            return CreatedAtAction(nameof(GetClient), new { id = client.IdClient }, client);
        }

        // PUT: api/Clients/5
        [HttpPut("{id}")]
        public IActionResult PutClient(long id, Client client)
        {
            if (id != client.IdClient)
                return BadRequest("Id mismatch");

            _clientService.Update(client);
            _clientService.Commit();

            return NoContent();
        }

        // DELETE: api/Clients/5
        [HttpDelete("{id}")]
        public IActionResult DeleteClient(long id)
        {
            var client = _clientService.GetById(id);

            if (client == null)
                return NotFound();

            _clientService.Delete(client);
            _clientService.Commit();

            return NoContent();
        }

        // GET: api/Clients/statuts
        [HttpGet("statuts")]
        public ActionResult<IEnumerable<string>> GetStatuts()
        {
            var statuts = Enum.GetNames(typeof(Statut)); // ["BLOCKED", "UNBLOCKED"]
            return Ok(statuts);
        }


        [HttpPost("login")]
        public async Task<ActionResult> Login([FromBody] LoginClientDto dto)
        {
            if (!ModelState.IsValid)
                return BadRequest(ModelState);

            var client = await _clientService.AuthenticateAsync(dto.login, dto.pass);

            if (client == null)
                return Unauthorized(new { message = "Email ou mot de passe incorrect" });

            return Ok(new
            {
                message = "Connexion réussie",
                client
            });
        }
    }
}
//dotnet run --urls "http://0.0.0.0:5138"
