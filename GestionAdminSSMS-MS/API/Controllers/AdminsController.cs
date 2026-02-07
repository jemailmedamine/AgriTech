using Microsoft.AspNetCore.Http;
using Microsoft.AspNetCore.Mvc;
using Microsoft.EntityFrameworkCore;
using Project.DTO;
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
    public class AdminsController : ControllerBase
    {
        private readonly IServiceAdmin _adminService;

        public AdminsController(IServiceAdmin adminService)
        {
            _adminService = adminService;
        }

        // GET: api/Admins
        [HttpGet]
        public ActionResult<IEnumerable<Admin>> GetAdmins()
        {
            return Ok(_adminService.GetAll());
        }

        // GET: api/Admins/5
        [HttpGet("{id}")]
        public ActionResult<Admin> GetAdmin(int id)
        {
            var admin = _adminService.GetById(id);

            if (admin == null)
                return NotFound();

            return Ok(admin);
        }

        // POST: api/Admins
        [HttpPost]
        public ActionResult<Admin> PostAdmin(Admin admin)
        {
            _adminService.Add(admin);
            _adminService.Commit();

            return CreatedAtAction(nameof(GetAdmin), new { id = admin.IdAdmin }, admin);
        }

        // PUT: api/Admins/5
        [HttpPut("{id}")]
        public IActionResult PutAdmin(int id, Admin admin)
        {
            if (id != admin.IdAdmin)
                return BadRequest("Id mismatch");

            _adminService.Update(admin);
            _adminService.Commit();

            return NoContent();
        }

        // DELETE: api/Admins/5
        [HttpDelete("{id}")]
        public IActionResult DeleteAdmin(int id)
        {
            var admin = _adminService.GetById(id);

            if (admin == null)
                return NotFound();

            _adminService.Delete(admin);
            _adminService.Commit();

            return NoContent();
        }

        [HttpPost("login")]
        public async Task<ActionResult> Login([FromBody] LoginAdminDto dto)
        {
            if (!ModelState.IsValid)
                return BadRequest(ModelState);

            var admin = await _adminService.AuthenticateAsync(dto.Login, dto.Password);

            if (admin == null)
                return Unauthorized(new { message = "login ou mot de passe incorrect" });

            return Ok(new
            {
                message = "Connexion réussie",
                admin
            });
        }
    }
}
