using Microsoft.EntityFrameworkCore;
using AspApp.Models;

namespace AspApp.Data;

public class AppDbContext : DbContext
{
    public AppDbContext(DbContextOptions<AppDbContext> options) : base(options)
    {
    }

    public DbSet<Landmark> Landmarks => Set<Landmark>();

    protected override void OnModelCreating(ModelBuilder modelBuilder)
    {
        base.OnModelCreating(modelBuilder);

        modelBuilder.Entity<Landmark>(entity =>
        {
            entity.HasKey(e => e.Id);
            entity.Property(e => e.Name).IsRequired().HasMaxLength(200);
            entity.Property(e => e.Category).IsRequired().HasMaxLength(100);
            entity.Property(e => e.Address).IsRequired().HasMaxLength(255);
            entity.Property(e => e.Region).IsRequired().HasMaxLength(50);
            
            // Index giúp tìm kiếm nhanh theo Category, Region và Tên
            entity.HasIndex(e => e.Category);
            entity.HasIndex(e => e.Region);
            entity.HasIndex(e => e.Name);
        });
    }
}
