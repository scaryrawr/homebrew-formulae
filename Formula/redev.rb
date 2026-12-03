class Redev < Formula
  desc "DevPod wrapper over SSH with port forwarding and notifications"
  homepage "https://github.com/scaryrawr/redev"
  url "https://github.com/scaryrawr/redev/archive/c9873fe0d16a11feb56154050ec87a7bf16a505a.tar.gz"
  # Upstream has no releases or tags; version tracks the pinned commit date.
  version "2026.08.01"
  sha256 "5eaa6e578a680f76d23e0618f500f214636e6bdd7bd7c2c86ca08474a2512548"
  # Upstream does not publish license metadata.
  license :cannot_represent
  head "https://github.com/scaryrawr/redev.git", branch: "main"

  depends_on "go" => :build

  def install
    system "go", "build", *std_go_args, "./cmd/redev"
  end

  test do
    system bin/"redev", "version"
  end
end
