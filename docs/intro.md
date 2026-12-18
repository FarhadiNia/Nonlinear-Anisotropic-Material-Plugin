---
hide-toc: true
---

<div id="overview" class="affiliations" role="group" aria-label="Research institutions">
  <a href="https://www.polytechnique.edu/" title="École Polytechnique">
    <img src="_static/affiliations/ecole-polytechnique.png" width="218" height="65" alt="École Polytechnique">
  </a>
  <a href="https://www.ip-paris.fr/en" title="Institut Polytechnique de Paris">
    <img src="_static/affiliations/ip-paris.png" width="197" height="76" alt="Institut Polytechnique de Paris">
  </a>
  <a href="https://portail.polytechnique.edu/lob/en" title="Laboratory for Optics and Biosciences">
    <img src="_static/affiliations/lob.webp" width="158" height="76" alt="Laboratoire d’optique et biosciences">
  </a>
</div>

# Nonlinear anisotropic material plugin

::: {container} introduction
A guide to modeling anisotropic second- and third-order optical nonlinearities in Ansys Lumerical FDTD. Learn how the tensorial material response is calculated, how to install the plugin, and how to define a material through the graphical interface or the Python API.
:::

This documentation was developed as part of the **FDTD Modeling of Coherent Multiphoton Microscopy** project at the Laboratory for Optics and Biosciences (LOB), École Polytechnique, Institut Polytechnique de Paris.

**Author** [Mohammad Reza Farhadinia](https://farhadinia.github.io/)<br>
**Supervisor** [Dr. Nicolas Olivier](https://nolab.github.io/Webpage/)

The plugin extends nonlinear material modeling to tensor components that couple different Cartesian electric-field components. This is particularly useful in second-harmonic generation (SHG) and third-harmonic generation (THG) microscopy, where the orientation of a material and excitation polarization both affect the induced nonlinear polarization.

::: {container} research-citation
**Related publication**

M. R. Farhadinia and N. Olivier, “Modeling coherent nonlinear microscopy of axially layered anisotropic materials using FDTD,” *Optics Express* **34**(20), 38325–38336 (2026).

[Published article](https://doi.org/10.1364/OE.603121) · [Supplementary document](https://doi.org/10.6084/m9.figshare.33920149.v2) · [FDTD scripts](https://doi.org/10.6084/m9.figshare.33833638.v1) · [Preprint](https://arxiv.org/abs/2603.06189)
:::

The guide assumes a local, frequency-independent nonlinear response with the tensor symmetries used in the paper. Begin with the [material model](#description-of-the-material-plugin) to understand the implementation, or go straight to [installation and configuration](#install-and-configure) if your plugin has already been compiled.

(description-of-the-material-plugin)=
## Description of the material plugin

### Why off-diagonal terms matter

Ordinary componentwise material updates can handle a response in which $P_x$ depends on $E_x$, $P_y$ on $E_y$ and $P_z$ on $E_z$. In an anisotropic nonlinear crystal, cross terms such as $E_yE_z$ or $E_x^2E_y$ can contribute to the polarization along any Cartesian axis. A material model must therefore have access to all three electric-field components.

Lumerical's [Flexible Material Plugin Framework](https://optics.synopsys.com/hc/en-us/articles/360034915213-Flexible-Material-Plugin-Framework) allows a custom C++ model to be called during the FDTD field-update cycle. The electric field is sampled on a staggered Yee grid, so its components are evaluated at distinct spatial positions. The plugin works with stored component values in order to evaluate the mixed nonlinear terms.

(field-update)=
### Electric-field update

At time $t_{n+1}$, the material-update expression in the original implementation is

$$
\left(U_i(t_{n+1}) + \chi^{(1)}_0\right)E_i(t_{n+1})
+\varrho_i^{(2)}(t_{n+1})+\varrho_i^{(3)}(t_{n+1})
=V_i(t_{n+1}).
$$

Here $i\in\{x,y,z\}$, and the normalized nonlinear polarization is $\varrho_i^{(k)}=P_i^{(k)}/\varepsilon_0$ for $k=2,3$.

| Symbol | Meaning |
| --- | --- |
| $E_i(t_n)$ | Cartesian electric-field component available at the previous time step |
| $U_i$ and $V_i$ | Quantities supplied by the Lumerical material-update framework |
| $\chi^{(1)}_0$ | Linear susceptibility contribution for the component being updated |
| $\varrho_i^{(2)}$ and $\varrho_i^{(3)}$ | Second- and third-order polarization divided by the vacuum permittivity |

For a sufficiently small time step, the mixed nonlinear terms can be evaluated using the stored fields at $t_n$, approximating $E_i(t_{n+1})$ in the nonlinear polarization by $E_i(t_n)$. This gives an explicit update for the next field value.

$$
E_i(t_{n+1}) =
\frac{V_i(t_{n+1})-\varrho_i^{(2)}(t_{n+1})
-\varrho_i^{(3)}(t_{n+1})}
{U_i(t_{n+1})+\chi^{(1)}_0}.
$$

The second- and third-order polarizations are evaluated using the stored fields at $t_n$ and the contracted tensors $\mathbf d$ and $\mathbf T$. If $\mathbf q_2(\mathbf E)$ and $\mathbf q_3(\mathbf E)$ denote the six quadratic and ten cubic field products, respectively, the update uses

$$
\begin{aligned}
\boldsymbol{\varrho}^{(2)}(t_{n+1})&\approx2\mathbf d\,\mathbf q_2(\mathbf E(t_n)),\\
\boldsymbol{\varrho}^{(3)}(t_{n+1})&\approx2\mathbf T\,\mathbf q_3(\mathbf E(t_n)).
\end{aligned}
$$

The full matrices, including the exact ordering of the field products, are shown in [nonlinear properties](#nonlinear-properties-of-material).

(algorithm-lumerical-plugin-algorithm-for-calculateex-function)=
### Field-update algorithm

The material plugin calls the C++ field-update functions in the sequence `calculateEx`, `calculateEy`, `calculateEz`. The original algorithm evaluates the nonlinear polarization components within `calculateEx` and retains the values needed by the subsequent component updates. The pseudocode summarizes this procedure.

::: {container} journal-algorithm
**Algorithm 1.** Lumerical material plugin — `calculateEx`

**Require** Tensor coefficients $T_{ij}$ and $d_{ij}$.

**Initialize** $E_i(t_{n+1})$, $\varrho_i^{(k)}(t_{n+1})$ and $\varrho_l^{(m)}(t_{n+1})$ as equally sized zero arrays.

1. **for** $l \gets 1$ **to** $3$ **do**
   1. Calculate $\varrho_l^{(2,3)}(t_{n+1})$.
2. **end for**
3. Update $\varrho_i^{(k)}(t_{n+1}) \gets \varrho_l^{(m)}(t_{n+1})$.
4. Calculate $E_x(t_{n+1})$ using the field-update expression.
5. **if** $\varrho_i^{(k)}(t_{n+1})$ is fully populated **then**
   1. Proceed to `calculateEy` and `calculateEz`.
6. **end if**
:::

The loop index $l$ runs over the three Cartesian components. The stored arrays allow the mixed products to be calculated using corresponding field samples, and the resulting polarization terms for $y$ and $z$ can be consumed when their individual update functions are called. Lumerical's full-tensorial $\chi^{(2)}$ example describes the component storage and field-update approach on which this algorithm is based.

(model-limitations)=
### Scope and numerical limitations

The implementation relies on the correspondence between indices in the stored $E_x$, $E_y$ and $E_z$ arrays. In the published work, the mesh ordering condition was satisfied for the axially layered geometries that were studied. The software can optimize the three polarizations independently in a more complicated geometry, so verify their correspondence before applying a full tensor in a new structure.

The staggered sampling of the Yee cell also introduces a spatial approximation. Strong near-field gradients on very small structures require particular care and mesh-convergence tests. The published simulations used the CPU solver, neglected linear dispersion for the numerical comparisons, and used nonlinear tensors satisfying Kleinman symmetry. These are important assumptions when transferring a material model to a different experiment.

For further details, see the Methods section of the [research article](https://doi.org/10.1364/OE.603121) and Lumerical's [advanced and custom material models](https://optics.ansys.com/hc/en-us/articles/360034394734-Advanced-and-custom-optical-material-models-in-FDTD-and-MODE).

(nonlinear-properties-of-material)=
## Nonlinear properties of materials

The constitutive relation connects the electric displacement field to the material polarization through

$$
\mathbf D = \varepsilon_0 \mathbf E+\mathbf P.
$$

For a material with only diagonal nonlinear contributions, the componentwise polarization has the form

$$
P_i=\varepsilon_0\chi^{(1)}_{ii}E_i
+\varepsilon_0\chi^{(2)}_{iii}E_i^2
+\varepsilon_0\chi^{(3)}_{iiii}E_i^3,
\quad i\in\{x,y,z\}.
$$

In the more general tensor notation, the response mixes the input field components.

$$
\begin{aligned}
\varrho^{(1)}_i &= \sum_j\chi^{(1)}_{ij}E_j,\\
\varrho^{(2)}_i &= \sum_{j,k}\chi^{(2)}_{ijk}E_j E_k,\\
\varrho^{(3)}_i &= \sum_{j,k,l}\chi^{(3)}_{ijkl}E_j E_k E_l.
\end{aligned}
$$

We use $\varrho_i^{(k)}=P_i^{(k)}/\varepsilon_0$ throughout. All field components in the products refer to the same material coordinate system. When entering tensor data, keep the axis convention, SI units, and normalization consistent with the physical coefficients of your material.

(full-tensorial-chi-1)=
### Linear response — $\chi^{(1)}$

$$
\begin{bmatrix}
\varrho^{(1)}_x\\
\varrho^{(1)}_y\\
\varrho^{(1)}_z
\end{bmatrix}=
\begin{bmatrix}
\chi^{(1)}_{11}&\chi^{(1)}_{12}&\chi^{(1)}_{13}\\
\chi^{(1)}_{21}&\chi^{(1)}_{22}&\chi^{(1)}_{23}\\
\chi^{(1)}_{31}&\chi^{(1)}_{32}&\chi^{(1)}_{33}
\end{bmatrix}
\begin{bmatrix}
E_x\\ E_y\\ E_z
\end{bmatrix}.
$$

The matrix is the general linear relation. The plugin assignment example shown later takes the three **diagonal** entries via `Chi1`. For an isotropic, nonmagnetic, lossless material with refractive index $n$, the linear susceptibility is $n^2-1$. The more general case of rotated linear anisotropy requires the appropriate material axes or Lumerical grid transformation attributes.

(full-tensorial-chi-2)=
### Second-order response — $\chi^{(2)}$

For a frequency-independent tensor with symmetric input indices, the 27 entries of the full rank-three tensor can be represented by 18 entries in a $3\times6$ contracted matrix. With the convention $\chi^{(2)}=2d$ for each corresponding component, the normalized polarization becomes

$$
\boldsymbol{\varrho}^{(2)} = 2\mathbf d\,\mathbf q_2,\quad
\boldsymbol{\varrho}^{(2)} =
\begin{bmatrix}
\varrho^{(2)}_x\\
\varrho^{(2)}_y\\
\varrho^{(2)}_z
\end{bmatrix}.
$$

::: {container} tensor-matrix
$$
\mathbf d =
\begin{bmatrix}
d_{11}&d_{12}&d_{13}&d_{14}&d_{15}&d_{16}\\
d_{21}&d_{22}&d_{23}&d_{24}&d_{25}&d_{26}\\
d_{31}&d_{32}&d_{33}&d_{34}&d_{35}&d_{36}
\end{bmatrix}.
$$
:::

The corresponding field-product vector is

$$
\mathbf q_2 =
\begin{bmatrix}
E_x^2 & E_y^2 & E_z^2 & 2E_yE_z & 2E_xE_z & 2E_xE_y
\end{bmatrix}^{\mathsf T}.
$$

The rows describe the output polarization direction. The six columns correspond to the field products `xx`, `yy`, `zz`, `yz`, `xz` and `xy`. The factor of two on mixed products accounts for the two permutations of the input indices. A nonzero $d_{14}$, for instance, produces a contribution $4d_{14}E_yE_z$ to $\varrho_x^{(2)}$.

| Plugin field | Field product | Entries (x, y, z) |
| --- | --- | --- |
| `d1` | $E_x^2$ | $d_{11},d_{21},d_{31}$ |
| `d2` | $E_y^2$ | $d_{12},d_{22},d_{32}$ |
| `d3` | $E_z^2$ | $d_{13},d_{23},d_{33}$ |
| `d4` | $2E_yE_z$ | $d_{14},d_{24},d_{34}$ |
| `d5` | $2E_xE_z$ | $d_{15},d_{25},d_{35}$ |
| `d6` | $2E_xE_y$ | $d_{16},d_{26},d_{36}$ |

The coefficients $d_{ij}$ have SI units of $\mathrm{m/V}$. If a source reports values in $\mathrm{pm/V}$, multiply by $10^{-12}$ when preparing the inputs. Confirm whether your data use $d$ or $\chi^{(2)}$ to avoid a factor-of-two error.

(full-tensorial-chi-3)=
### Third-order response — $\chi^{(3)}$

The corresponding rank-four tensor contains 81 entries before input-index symmetry is taken into account. For the material model used here, symmetric input products reduce the representation to a $3\times10$ matrix. Using the original plugin convention for $T$,

$$
\boldsymbol{\varrho}^{(3)}=2\mathbf T\,\mathbf q_3,\quad
\boldsymbol{\varrho}^{(3)} =
\begin{bmatrix}
\varrho^{(3)}_x\\
\varrho^{(3)}_y\\
\varrho^{(3)}_z
\end{bmatrix}.
$$

::: {container} tensor-matrix
$$
\mathbf T =
\begin{bmatrix}
T_{11}&T_{12}&T_{13}&T_{14}&T_{15}&T_{16}&T_{17}&T_{18}&T_{19}&T_{1,10}\\
T_{21}&T_{22}&T_{23}&T_{24}&T_{25}&T_{26}&T_{27}&T_{28}&T_{29}&T_{2,10}\\
T_{31}&T_{32}&T_{33}&T_{34}&T_{35}&T_{36}&T_{37}&T_{38}&T_{39}&T_{3,10}
\end{bmatrix}.
$$
:::

The associated field-product vector is

$$
\mathbf q_3 =
\begin{bmatrix}
E_x^3\\
E_y^3\\
E_z^3\\
3E_z^2E_x\\
3E_z^2E_y\\
3E_y^2E_z\\
3E_y^2E_x\\
3E_x^2E_y\\
3E_x^2E_z\\
6E_xE_yE_z
\end{bmatrix}.
$$

The multiplicities 3 and 6 account for the three permutations of two repeated indices and the six permutations of three distinct indices, respectively. As an example, $T_{17}$ couples $E_y^2E_x$ to the $x$ polarization. The factor of two outside the matrix is part of the original $T$ convention. If you start from uncontracted $\chi^{(3)}$ components, account for that convention before assigning the coefficients.

| Plugin field | Field product | Entries (x, y, z) |
| --- | --- | --- |
| `T1` | $E_x^3$ | $T_{11},T_{21},T_{31}$ |
| `T2` | $E_y^3$ | $T_{12},T_{22},T_{32}$ |
| `T3` | $E_z^3$ | $T_{13},T_{23},T_{33}$ |
| `T4` | $3E_z^2E_x$ | $T_{14},T_{24},T_{34}$ |
| `T5` | $3E_z^2E_y$ | $T_{15},T_{25},T_{35}$ |
| `T6` | $3E_y^2E_z$ | $T_{16},T_{26},T_{36}$ |
| `T7` | $3E_y^2E_x$ | $T_{17},T_{27},T_{37}$ |
| `T8` | $3E_x^2E_y$ | $T_{18},T_{28},T_{38}$ |
| `T9` | $3E_x^2E_z$ | $T_{19},T_{29},T_{39}$ |
| `T10` | $6E_xE_yE_z$ | $T_{1,10},T_{2,10},T_{3,10}$ |

The SI unit for the third-order susceptibility coefficients is $\mathrm{m^2/V^2}$. The original property labels in Lumerical use the text `(m/VV)`, preserved in the API examples. The symbols `T_110`, `T_210` and `T_310` in those scripts designate the tenth column.

(different-materials)=
### Material examples

(isotropic-chi-3)=
#### Isotropic $\chi^{(3)}$

When the third-order response is isotropic and satisfies the tensor symmetry used in the paper, its elements can be expressed in terms of a single scalar $\chi_0$ and Kronecker deltas.

$$
\chi_{ijkl}^{(3)}=\chi_0
(\delta_{ij}\delta_{kl}+\delta_{ik}\delta_{jl}+\delta_{il}\delta_{jk}).
$$

With the same product ordering as above, the reduced susceptibility matrix is

::: {container} tensor-matrix
$$
\chi_0\begin{bmatrix}
3&0&0&1&0&0&1&0&0&0\\
0&3&0&0&1&0&0&1&0&0\\
0&0&3&0&0&1&0&0&1&0
\end{bmatrix}.
$$
:::

The diagonal component $\chi^{(3)}_{xxxx}$ equals $3\chi_0$, whereas the mixed components such as $\chi^{(3)}_{xxyy}$ equal $\chi_0$. Consequently the instantaneous nonlinear polarization is proportional to $\mathbf E(E_x^2+E_y^2+E_z^2)$. This symmetry provides a simple check of the full-tensorial model. The scalar-isotropic plugin is convenient when this material symmetry is sufficient.

(calcite-calcium-carbonate-caco-3)=
#### Calcite (calcium carbonate, $\mathrm{CaCO_3}$)

The original documentation includes the following contracted $\chi^{(3)}$ pattern for calcite.

::: {container} tensor-matrix
$$
\begin{bmatrix}
\chi_{11}&0&0&\chi_{14}&0&0&\tfrac13\chi_{11}&0&0&\chi_{1,10}\\
0&\chi_{11}&0&0&\chi_{14}&-\chi_{1,10}&0&\tfrac13\chi_{11}&\chi_{1,10}&0\\
0&-\chi_{38}&\chi_{33}&0&0&\chi_{36}&0&\chi_{38}&\chi_{36}&0
\end{bmatrix}.
$$
:::

The zero entries, repeated entries and signs reflect the chosen tensor symmetry and crystal-axis convention. Treat this as a pattern of coefficients rather than a numerical dataset. For a particular calcite sample, obtain the appropriate values and reference axes from the material data, apply any necessary coordinate rotation, and convert to the $T$ convention used by the plugin.

(assigning-the-value-of-nonlinear-material)=
(install-and-configure)=
## Install and configure the material plugin

Two workflows are described here. The graphical method is convenient for entering or inspecting a small number of coefficients. The Python API is more convenient for reproducible material definitions, parameter sweeps and repeated simulations.

(adding-the-material-plugin-to-lumerical)=
(install-plugin)=
### Install the plugin in Lumerical

#### Build the material DLL

The plugin is a compiled C++ material model. If you already have a compatible binary for the selected [plugin version](#versions), proceed to installation. Otherwise, the paper's [supplementary document](https://doi.org/10.6084/m9.figshare.33920149.v2), Section 1, describes how the research model was constructed using the following Lumerical sample projects.

- `lorentzexample.zip` provides the project structure for building a material DLL.
- `chi2_dtensor_v1p1.zip` provides the existing full-tensorial second-order implementation, including its component-update and storage routines.

Obtain these templates from the vendor's [advanced and custom material models](https://optics.ansys.com/hc/en-us/articles/360034394734-Advanced-and-custom-optical-material-models-in-FDTD-and-MODE) resources.

1. Open a copy of the Lorentz material project in Visual Studio. The authors used Visual Studio 2013 for the documented build. Use compiler and SDK versions appropriate to your installed Lumerical release.
2. Follow the supplement's implementation instructions to adapt the C++ source and material-specific header, retaining the interface header `imaterialplugin.h`. In the combined model, each material-property vector supplies three components. Its registered inputs consist of the linear susceptibility, the six $d$ columns and the ten $T$ columns. The C++ definition must also include the terminating entry expected by the plugin framework.
3. Use a distinct registered name and identifier for each variant of the plugin. Ensure the source, header and property registration agree about the number and order of coefficients. The field-update implementation uses the routines described in the [algorithm](#algorithm-lumerical-plugin-algorithm-for-calculateex-function).
4. Build the Windows project for **Release**, **x64**. Look for the resulting DLL in the project's build-output directory, typically `x64\Release`, before installing it.

The linked supplement contains the exact implementation fragments. Follow those source instructions when preparing a binary. The original Lumerical sample projects must be obtained from the vendor under their distribution terms.

#### Place the compiled plugin

1. Obtain the compiled material DLL that corresponds to your Lumerical release and operating system. The documentation repository currently contains the guide and examples. The [published Lumerical FDTD scripts](https://doi.org/10.6084/m9.figshare.33833638.v1) provide the simulation scripts associated with the paper.
2. Close the Lumerical application before installing the file.
3. Locate the `bin\plugins\materials` directory within the Lumerical installation. Copy the compiled Windows `.dll` file into that directory. The original guide gives this destination pattern.

```{code-block} text
:caption: Windows · plugin destination

?:\???\Lumerical\v###\bin\plugins\materials\File_Name.dll
```

For the original v212 installation, the example folder is `C:\Program Files\Lumerical\v212\bin\plugins\materials`. Substitute your installation drive, root and release number. On Linux, Lumerical uses a compatible shared-object (`.so`) plugin. Refer to the [material plugin framework documentation](https://optics.synopsys.com/hc/en-us/articles/360034915213-Flexible-Material-Plugin-Framework) for the applicable installation layout.

4. Restart FDTD and open the Material Database. If the binary loads correctly, its registered material type will appear under **Add**. Use the actual registered name shown by the database when calling the Python API.

If the type does not appear, check that the binary is built for your platform and installed release, that it is in the correct materials directory, and that any required runtime dependencies are available.

For reproducing the article's simulations, enter the appropriate custom materials using the instructions in Sections 2A–2D of the [supplementary document](https://doi.org/10.6084/m9.figshare.33920149.v2), or import a compatible material database file (`.mdf`) if you have one. The material names referenced in any Lumerical script must match the installed database entries. Once the materials are defined, the simulation scripts can be run in the Lumerical scripting environment, or the simulation can be configured through the Python API.

(handy-method)=
### Method 1 — Lumerical Material Database

#### Open the Material Database

Start Lumerical FDTD and choose **Materials** from the main toolbar. The database is the central list of material definitions available to the simulation. Creating a new material here lets you reuse the same coefficients across multiple simulation objects.

```{figure} _extra/_images/Assigning_Value_1.jpg
:alt: Lumerical FDTD toolbar with the Materials button highlighted.
:class: setup-figure

The Materials button in the FDTD interface.
```

#### Add a new material

In the Material Database, click **Add**. Choose the plugin type corresponding to the nonlinear response you want to model. The screenshots are from the original documentation and illustrate the menu in the release used at the time.

```{figure} _extra/_images/Assigning_Value_2.jpg
:alt: Lumerical Material Database with the Add button highlighted.
:class: setup-figure

The Add command creates a new entry in the material list.
```

```{figure} _extra/_images/Assigning_Value_3.jpg
:alt: Material type menu with Chi_Three_Full_Tensorial_ISO_V_1_0_0 selected.
:class: setup-figure

The installed isotropic third-order material in the selection menu.
```

Rename the resulting material to a meaningful, unique name before entering coefficients. Keep that name available for the geometry assignment or the Python API.

(isotropic-chi-3-gui)=
#### Isotropic third-order material

Select the isotropic $\chi^{(3)}$ material if the nonlinear tensor is represented by a scalar. In the original material dialog, **Anisotropy** is set to **None**, and the two available parameters are `Chi1` and `Chi3`. `Chi1` describes the linear susceptibility, while `Chi3` is the scalar coefficient of the selected nonlinear model.

```{figure} _extra/_images/Assigning_Value_4.jpg
:alt: Isotropic plugin material properties showing Chi1 and Chi3.
:class: setup-figure

The original isotropic plugin with two scalar material parameters.
```

Enter the values using the conventions of the installed plugin and confirm the dialog. When a base material is also used, check the plugin's linear-susceptibility convention so that the linear response is included consistently.

(anisotropic)=
#### Full-tensorial nonlinear material

Choose the plugin supporting the required nonlinear orders. In the original combined second- and third-order material, select **Diagonal** under Anisotropy and set **Base Material** to **None** for the demonstrated standalone material configuration. The three columns `xx`, `yy` and `zz` in the dialog correspond to the three output polarization components of each vector of coefficients.

```{figure} _extra/_images/Assigning_Value_5.jpg
:alt: Combined anisotropic plugin showing Chi1 and d and T coefficient rows in xx, yy and zz columns.
:class: setup-figure

The full-tensorial material properties expose all contracted columns as three-component rows.
```

Fill in `Chi1` with the linear diagonal susceptibilities. Enter the $d$-matrix columns in fields `d1`–`d6` and the $T$-matrix columns in `T1`–`T10` when they are exposed by the chosen version. For example, `d4` contains $[d_{14},d_{24},d_{34}]$, which specifies the contributions of $2E_yE_z$ to the three polarization components.

The **Diagonal** GUI setting controls how the plugin's parameters are supplied. The mixed products within the nonlinear tensor still allow off-diagonal nonlinear coupling. Inspect the entries, save the material, and assign the new material name to the relevant structure in the Object Properties dialog.

(python-api)=
### Method 2 — Python API

The blocks below display the original Python code from the published notebook. They are static references with copy controls. To use them, you need a compatible local installation of Lumerical with its `lumapi.py` interface, access to the FDTD solver and the installed material plugin.

#### Step 1. Load the API and start FDTD

The initialization imports NumPy and Python's OS and import utilities, registers the Lumerical Python directory for DLL lookup on Windows, and loads the `lumapi.py` module from its installation location. The resulting `fdtd` object represents the FDTD session through which subsequent material commands are issued.

The paths containing `...` and `v###` are placeholders in the original example. Use the actual path and release on your system when adapting the example locally.

```{original-code} 4
:caption: Python · initialize the Lumerical session
```

After initialization, confirm that FDTD opened and that no API-loading or licensing error occurred. Keep the same session for the remaining steps.

#### Step 2. Create and name the material

The `addmaterial` command creates a Material Database entry of the specified registered type. The next calls give it an identifiable name and configure the diagonal parameter interface used for the tensor coefficient vectors. Substitute the registered plugin name and a consistent user-defined material name when using the example.

```{original-code} 5
:caption: Python · create the material
```

The original illustrative name `Your_Desired_Name` identifies the database entry for the rest of the workflow. Use the combined second- and third-order plugin if you intend to use both sets of fields in the following examples.

#### Step 3. Define the susceptibility coefficients

The linear response is specified by `Chi_11`, `Chi_22` and `Chi_33`. The 18 variables named `d_ij` represent the components of the second-order coefficient matrix. Thirty variables `T_ij` store the third-order coefficients in the precise order defined in the tensor section.

The following numerical values illustrate how those variables are populated. The second-order terms are zero, while a selection of cubic terms is nonzero. These are the original example's values. For quantitative simulations, substitute the coefficients of the material you are studying, in SI units and with the appropriate tensor convention.

```{original-code} 6
:caption: Python · define linear and nonlinear coefficients
```

#### Step 4. Pack the coefficients into Lumerical arrays

The API expects the material properties to contain arrays of shape $1\times3$ in the full-tensorial diagonal interface. The script allocates one array for the linear diagonal entries, six arrays for the columns of $d$, and ten arrays for the columns of $T$.

The zero-based indices 0, 1 and 2 correspond to the $x$, $y$ and $z$ output components. As an example, `d1` packs $d_{11}$, $d_{21}$ and $d_{31}$, rather than a row of the $d$ matrix. The same mapping applies to each of the ten third-order columns. This arrangement reproduces the three columns of the original GUI.

```{original-code} 7
:caption: Python · organize the tensor vectors
```

#### Step 5. Assign the arrays to the material

The final `setmaterial` calls write each array into its matching plugin property. The strings such as `d1 (m/V)` and `T1 (m/VV)` are the original registered property labels. They must match the fields exposed by the installed version.

```{original-code} 8
:caption: Python · assign the material properties
```

Open the Material Database to verify the values under the new material name. Then assign that material to the intended structure in your FDTD simulation. Creating the database entry alone does not attach it to a geometry or run the simulation.

(for-example)=
#### Complete example from the original notebook

The following block combines setup, material creation, tensor definitions, allocation and assignment. It records the original version-specific code for reference.

The example selects `Chi_Three_Full_Tensorial_V_1_1_0` and renames the material `Chi_Three_Full_Tensorial`, but some of its subsequent property assignments refer to `Chi_Two_Chi_Three_Full_Tensorial`. These are distinct names. Also, a third-order-only plugin does not necessarily expose the second-order fields shown in the combined workflow. Before using this block in a new project, check the actual material name and supported property list. The code is retained exactly as it was published.

```{original-code} 10
:caption: Python · original complete example
```

(special-case-isotropic-chi-3)=
#### Isotropic third-order example

The original scalar-plugin example defines `Chi_1` and `Chi_3` directly. It then writes the two values through the corresponding `Chi1` and `Chi3` properties. When setting an isotropic model in your installed Lumerical version, confirm the scalar parameter convention and anisotropy mode in the GUI because the older example uses its version-specific setting.

```{original-code} 12
:caption: Python · isotropic third-order material
```

(versions)=
### Plugin versions

The following registered names are from the original documentation. Choose the one that matches the required physical response and verify the spelling in your own Material Database.

| Plugin name | Nonlinear response | Coefficient interface |
| --- | --- | --- |
| `Chi_Two_Three_Full_Tensorial_V_1_1_0` | $\chi^{(2)}$ and $\chi^{(3)}$ | 6 second-order and 10 third-order vectors |
| `Chi_Three_Full_Tensorial_V_1_1_0` | $\chi^{(3)}$ | 10 third-order vectors |
| `Chi_Two_Full_Tensorial_V_1_0_0` | $\chi^{(2)}$ | 6 second-order vectors |
| `Chi_Three_Full_Tensorial_ISO_V_1_0_0` | Isotropic $\chi^{(3)}$ | A scalar third-order coefficient |

(validation)=
### Verify the material definition

Before using a new tensor in a quantitative nonlinear microscopy simulation:

1. Check that the selected plugin exposes the expected fields, and confirm the three Cartesian components of each parameter in the Material Database.
2. Check that the material is assigned to the required simulation object, including its orientation and the intended linear properties.
3. Verify that the mesh ordering condition discussed in the paper is satisfied for your geometry. Consult the vendor's [advanced and custom optical material models](https://optics.ansys.com/hc/en-us/articles/360034394734-Advanced-and-custom-optical-material-models-in-FDTD-and-MODE) and the associated mesh-check example.
4. Test a simple reference configuration using the CPU solver. With the nonlinear coefficients set to zero, the model should reduce to its specified linear response. For a nonzero nonlinear response, inspect the monitored spectrum near $2\omega$ or $3\omega$ as appropriate, and check convergence against smaller spatial and temporal discretization.
5. Verify the polarization dependence against an appropriate analytical calculation or the reference geometries in the published work. The original paper tests isotropic and anisotropic material responses for axially layered samples.

(references)=
## References and source files

- M. R. Farhadinia and N. Olivier, [Modeling coherent nonlinear microscopy of axially layered anisotropic materials using FDTD](https://doi.org/10.1364/OE.603121), *Optics Express* **34**(20), 38325–38336 (2026). See the Methods and supplementary materials for the material-specific equations and numerical assumptions.
- [Supplementary document (material plugins and simulation parameters)](https://doi.org/10.6084/m9.figshare.33920149.v2) and [Lumerical FDTD scripts](https://doi.org/10.6084/m9.figshare.33833638.v1), Optica Publishing Group, Figshare (2026).
- Lumerical Inc., [Material plugin — full tensorial frequency-independent chi2](https://optics.ansys.com/hc/en-us/article_attachments/46344379114259) (May 2018), including the cross-component field-update approach.
- Ansys Lumerical, [Flexible Material Plugin Framework](https://optics.synopsys.com/hc/en-us/articles/360034915213-Flexible-Material-Plugin-Framework) and [Advanced and custom optical material models](https://optics.ansys.com/hc/en-us/articles/360034394734-Advanced-and-custom-optical-material-models-in-FDTD-and-MODE).
- Ansys Lumerical, [Creating anisotropic optical materials in FDTD and MODE](https://optics.ansys.com/hc/en-us/articles/360034394694-Creating-anisotropic-optical-materials-in-FDTD-and-MODE) and [Python API session management](https://optics.synopsys.com/hc/en-us/articles/360041873053-Session-Management-Python-API).

### Original documentation sources

The original Jupyter Book sources remain available for comparison and reproducibility. The snippets above are included directly from the archived assignment notebook without executing or modifying its code.

- <a href="_sources/description.ipynb" download>Material description notebook</a>
- <a href="_sources/assign-value.ipynb" download>Material assignment notebook</a>
- <a href="_sources/nonlinear.md" download>Nonlinear material equations (Markdown)</a>
- <a href="_sources/add-dll-file.md" download>Original installation instructions (Markdown)</a>
- [All archived sources and project repository](https://github.com/FarhadiNia/Nonlinear-Anisotropic-Material-Plugin/tree/main/docs/_extra/_sources)

<details class="archived-cell">
<summary>Archived syntax-test cell from the source notebook</summary>

The assignment notebook also contains a standalone syntax-test cell, which recorded a Python `SyntaxError` in the old book. It is preserved here for completeness and does not belong to the material setup sequence.

```{original-code} 3
:caption: Python · archived syntax-test cell
```

</details>
