
{
  description = "Ambiente de desenvolvimento IC";

  inputs = {
    nixpkgs.url = "github:NixOS/nixpkgs/nixos-unstable";
  };

  outputs = { self, nixpkgs }:
    let
      system = "x86_64-linux";
      pkgs = import nixpkgs { inherit system; };
    in {
      devShells.${system}.default = pkgs.mkShell {
        buildInputs = [
          pkgs.python3
          pkgs.python313Packages.pandas
          pkgs.python313Packages.biopython
          pkgs.python313Packages.tqdm
          pkgs.python313Packages.ete3
          pkgs.python313Packages.tkinter
          pkgs.python313Packages.matplotlib
          pkgs.python313Packages.seaborn
          pkgs.python313Packages.scikit-learn
          pkgs.python313Packages.openpyxl
        ];

        shellHook = ''
          echo "Ambiente de Desenvolvimento IC carregado!"
          echo "Python: $(python --version)"
        '';
      };
    };
}
