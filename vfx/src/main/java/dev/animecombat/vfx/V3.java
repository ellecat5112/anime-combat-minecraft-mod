package dev.animecombat.vfx;

/** Minimal immutable vector for the platform-independent VFX emitter. */
public record V3(double x, double y, double z) {
   public static final V3 ZERO = new V3(0.0, 0.0, 0.0);
   public static final V3 UP = new V3(0.0, 1.0, 0.0);

   public V3 add(V3 o) {
      return new V3(this.x + o.x, this.y + o.y, this.z + o.z);
   }

   public V3 add(double dx, double dy, double dz) {
      return new V3(this.x + dx, this.y + dy, this.z + dz);
   }

   public V3 sub(V3 o) {
      return new V3(this.x - o.x, this.y - o.y, this.z - o.z);
   }

   public V3 scale(double k) {
      return new V3(this.x * k, this.y * k, this.z * k);
   }

   public double dot(V3 o) {
      return this.x * o.x + this.y * o.y + this.z * o.z;
   }

   public V3 cross(V3 o) {
      return new V3(this.y * o.z - this.z * o.y, this.z * o.x - this.x * o.z, this.x * o.y - this.y * o.x);
   }

   public double lengthSqr() {
      return this.x * this.x + this.y * this.y + this.z * this.z;
   }

   public double length() {
      return Math.sqrt(this.lengthSqr());
   }

   public V3 normalize() {
      double l = this.length();
      return l < 1.0E-9 ? ZERO : this.scale(1.0 / l);
   }

   public double distance(V3 o) {
      return this.sub(o).length();
   }

   public static V3 of(VfxPart.Vec v) {
      return new V3(v.x(), v.y(), v.z());
   }
}
