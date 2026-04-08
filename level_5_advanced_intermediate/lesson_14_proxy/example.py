"""
============================================================
PROXY PATTERN — Image Gallery
============================================================

WHAT IS THE PROXY PATTERN?
----------------------------
A PROXY is a stand-in for something else. It has the SAME interface
as the real thing, but controls access to it.

Think of a security guard at a building entrance. Visitors interact
with the guard (the proxy), not the CEO directly. The guard:
  - Checks your ID before letting you in (Protection Proxy)
  - Records who entered and when (Logging Proxy)
  - Might hold your request until the CEO is available (Virtual Proxy)

From the visitor's perspective, they are "talking to the building" —
they don't see or care about the details of how the guard works.
The INTERFACE (sign in, state your purpose) is the same whether you
get through immediately or get blocked.

THE PROBLEM this pattern solves:
  You have a gallery of 100 high-resolution images.
  If you load ALL of them when the gallery opens, it takes minutes and
  uses gigabytes of RAM — even for images the user never looks at!

  Without Proxy: you are forced to choose between "load everything upfront"
  (slow startup) or build complex conditional loading logic everywhere.

  With Proxy: each image slot holds a VirtualProxyImage. Loading is deferred
  until the user actually LOOKS at that specific image (lazy loading).
  The rest of your code doesn't change at all!

THE TWO PROXY TYPES demonstrated here:
  1. VIRTUAL PROXY (lazy loading):
     - Does NOT create the expensive RealImage when initialized.
     - Creates RealImage on the FIRST call to display().
     - On subsequent calls, reuses the already-loaded RealImage.
     - Good for: large files, slow network resources, expensive objects.

  2. PROTECTION PROXY (access control):
     - Wraps any Image and checks the user's ROLE before allowing display.
     - If permitted: forwards the call to the real image.
     - If denied: blocks the call and explains why.
     - Good for: user authentication, role-based access control, age restrictions.

REAL-WORLD ANALOGY — Security Guard:
  The real OBJECT is the CEO (busy, expensive to disturb).
  The PROXY is the security guard (standing in front of the CEO).
  - Lazy loading proxy = "Don't wake the CEO until someone actually needs them."
  - Protection proxy = "Check if this visitor is authorized before letting them in."
  The visitor uses the SAME actions (knock, state purpose) for both the guard
  and the CEO — the INTERFACE is identical.

KEY INSIGHT — Same Interface:
  Both proxies implement the EXACT SAME Image interface as RealImage.
  Client code (ImageGallery) works with Image objects and cannot tell
  whether it holds a proxy or a real image. This is the core of the pattern.
============================================================
"""

from abc import ABC, abstractmethod
# List and Optional are type hint helpers.
# Optional[X] means "either X or None" — the value might not exist yet.
from typing import List, Optional


# ===========================================================================
# SHARED INTERFACE — the contract that proxy and real image both follow
# ===========================================================================

class Image(ABC):
    """
    The SUBJECT INTERFACE — the contract that both the Proxy and the
    RealImage must honour.

    By implementing this same interface:
    - VirtualProxyImage can stand in for RealImage wherever Image is expected.
    - ProtectionProxy can wrap any Image object.
    - ImageGallery only needs to know about 'Image' — it works with proxies
      and real images interchangeably, without knowing the difference.

    This is the FUNDAMENTAL requirement of the Proxy pattern:
    the proxy must have the same interface as the real thing.
    """

    @abstractmethod
    def display(self) -> None:
        """Show this image on screen."""
        pass

    @abstractmethod
    def get_filename(self) -> str:
        """Return the filename of this image."""
        pass


# ===========================================================================
# REAL IMAGE — the expensive object we want to control access to
# ===========================================================================

class RealImage(Image):
    """
    The REAL SUBJECT — represents a high-resolution image loaded from disk.

    IMPORTANT: This class is EXPENSIVE to create.
    The constructor (_load_from_disk) simulates a slow, resource-intensive
    operation (in a real app: reading megabytes from disk or downloading
    from a server, which can take several seconds).

    We want to AVOID creating RealImage objects unless absolutely necessary.
    That is why we use the VirtualProxyImage to defer this until needed.
    """

    def __init__(self, filename: str) -> None:
        self._filename = filename
        # Loading happens IMMEDIATELY in __init__ — this is the expensive part.
        self._load_from_disk()
        # KEY: Every time you write RealImage("photo.jpg"), this runs immediately.
        # If you create 100 of them, the loading happens 100 times right away.

    def _load_from_disk(self) -> None:
        """
        Simulate a slow, expensive disk read.

        In a real application, this could:
        - Read a 10MB image file from disk
        - Download an image from a remote server
        - Decompress a compressed image
        All of which take time and memory.

        The underscore prefix (_load_from_disk) signals this is a "private"
        method — only this class should call it.
        """
        print(f"  [RealImage] Loading '{self._filename}' from disk... (expensive!)")

    def display(self) -> None:
        """Show the image. Assumes the image is already loaded."""
        print(f"  [RealImage] Displaying '{self._filename}'")

    def get_filename(self) -> str:
        return self._filename


# ===========================================================================
# PROXY 1: Virtual Proxy — lazy loading
# ===========================================================================

class VirtualProxyImage(Image):
    """
    PROXY TYPE 1: Virtual Proxy (Lazy Loading Proxy).

    "Lazy" means "don't do work until it is actually needed."
    "Eager" (the opposite) means "do it right away, just in case."

    This proxy stands in for a RealImage but delays the expensive load
    until the very first time display() is called.

    LIFECYCLE:
    1. VirtualProxyImage("vacation.jpg") created → CHEAP, just stores filename
    2. User calls proxy.get_filename() → returns filename WITHOUT loading image
    3. User calls proxy.display() first time → NOW creates RealImage (expensive!)
    4. User calls proxy.display() again → REUSES already-loaded RealImage (cheap!)

    ANALOGY: An online shopping thumbnail.
    You see a low-res thumbnail immediately (the proxy).
    Only when you CLICK on the item does the full high-res photo load (the real image).
    """

    def __init__(self, filename: str) -> None:
        self._filename = filename

        # KEY: _real_image starts as None — the RealImage is NOT created yet.
        # Optional[RealImage] means "either a RealImage or None."
        self._real_image: Optional[RealImage] = None

        # This line is CHEAP — just storing a string and setting None.
        # No disk access, no memory allocation for the actual image data.
        print(f"  [VirtualProxy] Created proxy for '{filename}' (not loaded yet)")

    def _ensure_loaded(self) -> None:
        """
        Check if the real image has been loaded. If not, load it now.

        This is the LAZY LOADING mechanism.
        "_ensure_loaded" is called internally before any operation
        that needs the real image data.

        'if self._real_image is None' — None means "not loaded yet"
        After creating the RealImage, self._real_image is no longer None,
        so future calls to _ensure_loaded() skip the expensive creation.
        """
        if self._real_image is None:
            # First access — create the RealImage NOW (triggers the expensive load)
            print(f"  [VirtualProxy] First access — triggering load...")
            self._real_image = RealImage(self._filename)
        # If _real_image is already set (not None), do nothing — reuse it.

    def display(self) -> None:
        """
        Display the image, loading it first if necessary.

        FIRST CALL: _ensure_loaded() creates RealImage (expensive), then displays.
        SUBSEQUENT CALLS: _ensure_loaded() does nothing (already loaded), just displays.
        """
        self._ensure_loaded()          # make sure the real image exists
        self._real_image.display()     # delegate to the real image

    def get_filename(self) -> str:
        """
        Return the filename WITHOUT loading the full image.

        KEY INSIGHT: get_filename() doesn't need the actual image data —
        it only needs the filename string that the proxy already stores.
        So we can answer this call WITHOUT triggering the expensive load.
        This is one advantage of the proxy: some operations can be handled
        cheaply without involving the real object at all.
        """
        return self._filename  # available without loading the full image!


# ===========================================================================
# PROXY 2: Protection Proxy — access control
# ===========================================================================

class ProtectionProxy(Image):
    """
    PROXY TYPE 2: Protection Proxy (Access Control Proxy).

    This proxy wraps ANY Image object (could be a RealImage or even
    another proxy) and checks permissions before allowing display().

    ANALOGY: The security guard.
    - The real image = the CEO.
    - The ProtectionProxy = the guard at the door.
    - The user role = the visitor's badge level.
    - If the badge grants access to this type of content → let them through.
    - If not → turn them away with a polite explanation.

    HOW IT WORKS:
    1. ProtectionProxy stores a reference to the inner image AND the user's role.
    2. When display() is called, it checks the role against file type permissions.
    3. If permitted → calls self._image.display() (forwards to the real image).
    4. If denied    → prints an access-denied message and does NOT call display().

    CHAINING: You can wrap a VirtualProxyImage inside a ProtectionProxy!
    This creates a "proxy chain": ProtectionProxy → VirtualProxyImage → RealImage.
    Access control runs first; only if permitted does the lazy load happen.
    This means the expensive RealImage is NEVER created if access is denied.
    """

    # Class-level constant: which roles can access which file extensions.
    # This is a DICTIONARY of LISTS:
    #   ROLE_PERMISSIONS["admin"] → ["jpg", "png", "gif", "tiff", "raw"]
    # NOTE FOR BEGINNERS: A class variable (defined here, outside __init__)
    # is SHARED by ALL instances of ProtectionProxy. It's like a shared
    # lookup table — not copied for each object.
    ROLE_PERMISSIONS = {
        "admin":  ["jpg", "png", "gif", "tiff", "raw"],  # admins see everything
        "editor": ["jpg", "png", "gif"],                 # editors see web formats
        "viewer": ["jpg", "png"],                         # viewers see basic formats only
        "guest":  [],                                     # guests see nothing
    }

    def __init__(self, image: Image, user_role: str) -> None:
        # Store the wrapped image object (could be RealImage, VirtualProxy, etc.)
        self._image     = image
        # Store the user's role for permission checking.
        self._user_role = user_role

    def _get_extension(self) -> str:
        """
        Extract the file extension from the image's filename.

        rsplit(".", 1) splits from the RIGHT, stopping after 1 split.
        "photo.vacation.jpg".rsplit(".", 1) → ["photo.vacation", "jpg"]
        [-1] takes the last element → "jpg"
        .lower() makes it lowercase so "JPG" and "jpg" both match.

        If there's no "." in the filename, return "" (empty string).
        """
        filename = self._image.get_filename()
        return filename.rsplit(".", 1)[-1].lower() if "." in filename else ""

    def _has_permission(self) -> bool:
        """
        Check if the current user role can view this file type.

        .get(self._user_role, []) looks up the role in ROLE_PERMISSIONS.
        If the role isn't in the dictionary, it defaults to [] (empty list = no access).
        Then we check if the file extension is IN the allowed list.
        """
        allowed = self.ROLE_PERMISSIONS.get(self._user_role, [])
        return self._get_extension() in allowed

    def display(self) -> None:
        """
        Check permission, then either display the image or deny access.

        KEY: If access is denied, self._image.display() is NEVER called.
        This means if _image is a VirtualProxyImage, the expensive RealImage
        is NEVER created when access is denied. Very efficient!
        """
        if self._has_permission():
            # Access granted — announce it, then forward to the real image.
            print(f"  [ProtectionProxy] Access granted for role '{self._user_role}'")
            self._image.display()  # delegate to the wrapped image
        else:
            # Access denied — explain why, do NOT call self._image.display().
            print(
                f"  [ProtectionProxy] ACCESS DENIED — role '{self._user_role}' "
                f"cannot view .{self._get_extension()} files"
            )

    def get_filename(self) -> str:
        """
        Return the filename from the wrapped image.
        Permission is NOT checked for filename — anyone can see a filename.
        """
        return self._image.get_filename()


# ===========================================================================
# GALLERY — client code that only knows about the Image interface
# ===========================================================================

class ImageGallery:
    """
    The CLIENT — uses a list of Image objects without knowing their concrete type.

    This gallery might hold:
    - RealImage objects (pre-loaded, eager)
    - VirtualProxyImage objects (lazy, load on first display)
    - ProtectionProxy objects (access-controlled)
    - Or even chained proxies (ProtectionProxy wrapping a VirtualProxyImage)

    The gallery doesn't know or care which type each Image is.
    It just calls display() on each one and lets polymorphism handle the rest.

    KEY INSIGHT: This is what "programming to an interface" looks like.
    ImageGallery depends on 'Image' (abstract), not on any concrete class.
    """

    def __init__(self) -> None:
        # List of Image objects — could be any mix of types.
        self._images: List[Image] = []

    def add_image(self, image: Image) -> None:
        """Add any Image-compatible object to the gallery."""
        self._images.append(image)

    def display_all(self) -> None:
        """
        Display every image in the gallery.

        NOTE: For VirtualProxyImages that haven't been accessed yet,
        THIS is when they will trigger their expensive first load.
        For ProtectionProxies, access control runs here.
        The gallery doesn't need to know any of this — it just calls display().
        """
        print(f"\n  --- Gallery: displaying {len(self._images)} image(s) ---")
        for i, img in enumerate(self._images, 1):
            # enumerate(list, 1) gives: (1, item1), (2, item2), ...
            # The 1 makes it start counting from 1 instead of 0.
            print(f"\n  Image {i}: {img.get_filename()}")
            img.display()

    def display_at(self, index: int) -> None:
        """
        Display the image at a specific index.

        Useful for a gallery where users click individual images.
        Only THAT image triggers a load (if using virtual proxies).
        All un-clicked images stay unloaded → memory savings!
        """
        if 0 <= index < len(self._images):
            print(f"\n  --- Displaying image at index {index} ---")
            self._images[index].display()
        else:
            print(f"  Invalid index: {index}")


# ===========================================================================
# DEMO — see the two proxy types in action
# ===========================================================================

def separator(title: str) -> None:
    """Print a visual separator with a title."""
    print(f"\n{'='*60}")
    print(f"  {title}")
    print(f"{'='*60}")


if __name__ == "__main__":

    # ------------------------------------------------------------------
    # DEMO 1: Virtual Proxy — lazy loading
    # Create 4 proxies (CHEAP), then only display some of them.
    # Only displayed images trigger the expensive RealImage creation.
    # ------------------------------------------------------------------
    separator("Demo 1: Virtual Proxy — lazy loading")

    print("\n  Step 1: Creating 4 proxy images (NO loading happens yet)")
    proxies = [
        VirtualProxyImage("vacation_001.jpg"),
        VirtualProxyImage("vacation_002.jpg"),
        VirtualProxyImage("vacation_003.jpg"),
        VirtualProxyImage("vacation_004.jpg"),
    ]
    # At this point: 4 proxy objects exist, but ZERO RealImages have been created.
    # No expensive disk reads have happened. All 4 proxies just store filenames.

    print("\n  Step 2: Displaying only image 0 (load triggered NOW)")
    proxies[0].display()
    # This is the FIRST call to proxies[0].display().
    # _ensure_loaded() creates RealImage("vacation_001.jpg") — expensive load!
    # Then delegates to RealImage.display().

    print("\n  Step 3: Displaying image 0 again (already loaded, no disk read)")
    proxies[0].display()
    # This is the SECOND call. _ensure_loaded() sees _real_image is NOT None.
    # No loading needed — just calls the existing RealImage's display().

    print("\n  Step 4: Displaying image 2 (load triggered NOW)")
    proxies[2].display()
    # vacation_002.jpg (index 1) was NEVER displayed — it was never loaded.
    # vacation_003.jpg (index 2) gets loaded now for the first time.

    print("\n  Note: Images 1 and 3 were NEVER loaded (saved memory and time)")
    # This is the whole benefit: we saved 2 expensive loads by never asking
    # for images that weren't needed.

    # ------------------------------------------------------------------
    # DEMO 2: Protection Proxy — access control by user role.
    # Each role has different file type permissions.
    # ------------------------------------------------------------------
    separator("Demo 2: Protection Proxy — access control")

    raw_file = VirtualProxyImage("studio_photo.raw")   # professional format
    jpg_file = VirtualProxyImage("holiday_snap.jpg")

    roles = ["admin", "editor", "viewer", "guest"]

    for role in roles:
        print(f"\n  --- User role: '{role}' ---")
        # Wrap BOTH image proxies in ProtectionProxies for this role.
        proxy_raw = ProtectionProxy(raw_file, role)
        proxy_jpg = ProtectionProxy(jpg_file, role)
        proxy_raw.display()  # admin: granted; editor: denied (no .raw); etc.
        proxy_jpg.display()  # admin/editor/viewer: granted; guest: denied

    # ------------------------------------------------------------------
    # DEMO 3: Gallery with mixed image types.
    # Gallery holds VirtualProxyImages AND one pre-loaded RealImage.
    # ------------------------------------------------------------------
    separator("Demo 3: Gallery with mixed proxies")

    gallery = ImageGallery()
    # Add lazy-loading proxies — NOT loaded yet
    gallery.add_image(VirtualProxyImage("landscape.jpg"))
    gallery.add_image(VirtualProxyImage("portrait.png"))
    # Add a RealImage directly — loads IMMEDIATELY when added
    gallery.add_image(RealImage("thumbnail.jpg"))

    print("\n  Calling display_all — only the RealImage was pre-loaded.")
    gallery.display_all()
    # When display_all() runs, the two VirtualProxyImages will load for the first time.
    # The RealImage is already loaded (from when we added it).

    # ------------------------------------------------------------------
    # DEMO 4: Proxy chaining — wrapping a VirtualProxy inside a ProtectionProxy.
    # The chain: ProtectionProxy → VirtualProxyImage → RealImage
    # Access control runs FIRST; if denied, RealImage is NEVER created.
    # ------------------------------------------------------------------
    separator("Demo 4: Chaining proxies (protection + virtual)")

    # A viewer cannot see .tiff files.
    # The VirtualProxy is wrapped in ProtectionProxy.
    # When display() is called:
    #   1. ProtectionProxy checks: is "viewer" allowed to see .tiff? NO.
    #   2. Access denied — ProtectionProxy does NOT call VirtualProxy.display().
    #   3. VirtualProxy's _ensure_loaded() is NEVER called.
    #   4. RealImage("confidential_chart.tiff") is NEVER created.
    protected_lazy = ProtectionProxy(
        VirtualProxyImage("confidential_chart.tiff"),
        user_role="viewer"  # viewers cannot access .tiff
    )

    print("\n  Viewer attempts to display a .tiff file:")
    protected_lazy.display()   # → denied, VirtualProxy never loads!

    # An admin CAN see .tiff files.
    authorized_lazy = ProtectionProxy(
        VirtualProxyImage("financial_report.tiff"),
        user_role="admin"   # admins can access everything
    )

    print("\n  Admin attempts to display a .tiff file:")
    authorized_lazy.display()
    # → ProtectionProxy grants access
    # → calls VirtualProxy.display()
    # → VirtualProxy sees it hasn't loaded yet → creates RealImage (load happens NOW!)
    # → RealImage.display() shows the image
