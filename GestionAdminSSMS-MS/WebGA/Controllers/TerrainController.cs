using Microsoft.AspNetCore.Http;
using Microsoft.AspNetCore.Mvc;
using Microsoft.AspNetCore.Mvc.Rendering;
using Microsoft.VisualStudio.Web.CodeGenerators.Mvc.Templates.BlazorIdentity.Pages;
using Projet.Entities;
using Projet.Services.Interfaces;

namespace WebGA.Controllers
{
    public class TerrainController : Controller
    {
        private readonly IServiceTerrain terrainSrv;
        private readonly IServiceClient clientSrv;

        public TerrainController(IServiceTerrain terrainSrv, IServiceClient clientSrv)
        {
            this.terrainSrv = terrainSrv;   
            this.clientSrv = clientSrv;
        }
        // GET: TerrainController
        public ActionResult Index()
        {
            return View(terrainSrv.GetAll());
        }

        // GET: TerrainController/Details/5
        public ActionResult Details(long id)
        {
            return View(terrainSrv.GetById(id));
        }

        // GET: TerrainController/Create
        public ActionResult Create()
        {
            ViewBag.ClientId = new SelectList(clientSrv.GetAll(), "IdClient", "RefUnique");
            return View();
        }

        // POST: TerrainController/Create
        [HttpPost]
        [ValidateAntiForgeryToken]
        public ActionResult Create(Terrain terrain)
        {
            try
            {
                terrainSrv.Add(terrain);
                terrainSrv.Commit();
                return RedirectToAction(nameof(Index));
            }
            catch
            {
                return View();
            }
        }

        // GET: TerrainController/Edit/5
        public ActionResult Edit(long id)
        {
            var terrain = terrainSrv.GetById(id);
            if (terrain == null) return NotFound();

            ViewBag.ClientId = new SelectList(
                clientSrv.GetAll(),   
                "IdClient",
                "RefUnique",
                terrain.ClientId              // pré-sélection
            );

            return View(terrain);
        }

        // POST: TerrainController/Edit/5
        [HttpPost]
        [ValidateAntiForgeryToken]
        public ActionResult Edit( long id, Terrain terrain)
        {
            try
            {
                terrainSrv.Update(terrain);
                terrainSrv.Commit();
                return RedirectToAction(nameof(Index));
            }
            catch
            {
                return View();
            }
        }

        // GET: TerrainController/Delete/5
        public ActionResult Delete(long id)
        {
            return View(terrainSrv.GetById(id));
        }

        // POST: TerrainController/Delete/5
        [HttpPost]
        [ValidateAntiForgeryToken]
        public ActionResult Delete(long id, Terrain terrain)
        {
            try
            {
                terrainSrv.Delete(terrain);
                terrainSrv.Commit();
                return RedirectToAction(nameof(Index));
            }
            catch
            {
                return View();
            }
        }
    }
}
