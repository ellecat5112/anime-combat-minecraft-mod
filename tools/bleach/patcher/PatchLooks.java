import java.lang.classfile.*;
import java.lang.classfile.instruction.*;
import java.lang.constant.*;
import java.nio.file.*;

/** Looks.<clinit>: NAMESPACES = BleachLooks.extend(new String[]{...}). */
public class PatchLooks {
    public static void main(String[] a) throws Exception {
        ClassFile cf = ClassFile.of();
        ClassModel cm = cf.parse(Files.readAllBytes(Path.of(a[0])));
        int[] hits = {0};
        byte[] out = cf.transformClass(cm, ClassTransform.transformingMethodBodies(
            m -> m.methodName().equalsString("<clinit>"),
            (cb, e) -> {
                if (e instanceof FieldInstruction fi && fi.opcode() == Opcode.PUTSTATIC && fi.name().equalsString("NAMESPACES")) {
                    hits[0]++;
                    cb.invokestatic(ClassDesc.of("dev.animecombat.bleach.BleachLooks"), "extend",
                        MethodTypeDesc.ofDescriptor("([Ljava/lang/String;)[Ljava/lang/String;"));
                }
                cb.with(e);
            }));
        if (hits[0] != 1) throw new IllegalStateException("NAMESPACES store not found: " + hits[0]);
        Files.write(Path.of(a[1]), out);
        System.out.println("patched Looks");
    }
}
