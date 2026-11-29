using System;
using UnityEngine;

[ExecuteInEditMode]
public class Lightbeam : MonoBehaviour
{
	public bool IsModifyingMesh;

	public Material DefaultMaterial;

	public LightbeamSettings Settings;

	public float RadiusTop
	{
		get
		{
			return Settings.RadiusTop;
		}
		set
		{
			Settings.RadiusTop = value;
		}
	}

	public float RadiusBottom
	{
		get
		{
			return Settings.RadiusBottom;
		}
		set
		{
			Settings.RadiusBottom = value;
		}
	}

	public float Length
	{
		get
		{
			return Settings.Length;
		}
		set
		{
			Settings.Length = value;
		}
	}

	public int Subdivisions
	{
		get
		{
			return Settings.Subdivisions;
		}
		set
		{
			Settings.Subdivisions = value;
		}
	}

	public int SubdivisionsHeight
	{
		get
		{
			return Settings.SubdivisionsHeight;
		}
		set
		{
			Settings.SubdivisionsHeight = value;
		}
	}

	public void GenerateBeam()
	{
		MeshFilter component = GetComponent<MeshFilter>();
		CombineInstance[] array = new CombineInstance[2];
		array[0].mesh = GenerateMesh(reverseNormals: false);
		array[0].transform = Matrix4x4.identity;
		array[1].mesh = GenerateMesh(reverseNormals: true);
		array[1].transform = Matrix4x4.identity;
		Mesh mesh = new Mesh();
		mesh.CombineMeshes(array);
		if (component.sharedMesh == null)
		{
			component.sharedMesh = new Mesh();
		}
		component.sharedMesh.Clear();
		component.sharedMesh.vertices = mesh.vertices;
		component.sharedMesh.uv = mesh.uv;
		component.sharedMesh.triangles = mesh.triangles;
		component.sharedMesh.tangents = mesh.tangents;
		component.sharedMesh.normals = mesh.normals;
	}

	private Mesh GenerateMesh(bool reverseNormals)
	{
		int num = Settings.Subdivisions * (Settings.SubdivisionsHeight + 1);
		num += Settings.SubdivisionsHeight + 1;
		Vector3[] array = new Vector3[num];
		Vector2[] array2 = new Vector2[num];
		Vector3[] array3 = new Vector3[num];
		int num2 = Settings.Subdivisions * 2 * Settings.SubdivisionsHeight * 3;
		int[] array4 = new int[num2];
		int num3 = Settings.SubdivisionsHeight + 1;
		float num4 = (float)System.Math.PI * 2f / (float)Settings.Subdivisions;
		float lengthFrac = Settings.Length / (float)Settings.SubdivisionsHeight;
		float num5 = 1f / (float)Settings.Subdivisions;
		float num6 = 1f / (float)Settings.SubdivisionsHeight;
		for (int i = 0; i < Settings.Subdivisions + 1; i++)
		{
			float xAngle = Mathf.Cos((float)i * num4);
			float yAngle = Mathf.Sin((float)i * num4);
			Vector3 vector = CalculateVertex(lengthFrac, xAngle, yAngle, 0, Settings.RadiusTop);
			Vector3 vector2 = CalculateVertex(lengthFrac, xAngle, yAngle, num3 - 1, Settings.RadiusBottom);
			Vector3 vector3 = vector2 - vector;
			for (int j = 0; j < num3; j++)
			{
				float radius = Mathf.Lerp(Settings.RadiusTop, Settings.RadiusBottom, num6 * (float)j);
				Vector3 vector4 = CalculateVertex(lengthFrac, xAngle, yAngle, j, radius);
				Vector3 vector5 = Vector3.Cross(vector3.normalized, new Vector3(vector4.x, 0f, vector4.z).normalized);
				vector5 = ((!reverseNormals) ? Vector3.Cross(vector5.normalized, vector3.normalized) : Vector3.Cross(vector3.normalized, vector5.normalized));
				int num7 = i * num3 + j;
				array[num7] = vector4;
				ref Vector2 reference = ref array2[num7];
				reference = new Vector2(num5 * (float)i, 1f - num6 * (float)j);
				ref Vector3 reference2 = ref array3[num7];
				reference2 = vector5.normalized;
				ref Vector2 reference3 = ref array2[num7];
				reference3 = new Vector2(num5 * (float)i, 1f - num6 * (float)j);
			}
		}
		int num8 = 0;
		for (int k = 0; k < Settings.Subdivisions; k++)
		{
			for (int l = 0; l < num3 - 1; l++)
			{
				int num9 = k * num3 + l;
				int num10 = num9 + 1;
				int num11 = num9 + num3;
				if (num11 >= num)
				{
					num11 %= num;
				}
				if (reverseNormals)
				{
					array4[num8++] = num9;
					array4[num8++] = num10;
					array4[num8++] = num11;
				}
				else
				{
					array4[num8++] = num10;
					array4[num8++] = num9;
					array4[num8++] = num11;
				}
				int num12 = num9 + 1;
				int num13 = num9 + num3;
				if (num13 >= num)
				{
					num13 %= num;
				}
				int num14 = num13 + 1;
				if (reverseNormals)
				{
					array4[num8++] = num12;
					array4[num8++] = num14;
					array4[num8++] = num13;
				}
				else
				{
					array4[num8++] = num12;
					array4[num8++] = num13;
					array4[num8++] = num14;
				}
			}
		}
		Mesh mesh = new Mesh();
		mesh.Clear();
		mesh.vertices = array;
		mesh.uv = array2;
		mesh.triangles = array4;
		mesh.normals = array3;
		mesh.RecalculateBounds();
		mesh.Optimize();
		CalculateMeshTangents(mesh);
		return mesh;
	}

	private static Vector3 CalculateVertex(float lengthFrac, float xAngle, float yAngle, int j, float radius)
	{
		float x = radius * xAngle;
		float z = radius * yAngle;
		return new Vector3(x, (float)j * (lengthFrac * -1f), z);
	}

	private static void CalculateMeshTangents(Mesh mesh)
	{
		int[] triangles = mesh.triangles;
		Vector3[] vertices = mesh.vertices;
		Vector2[] uv = mesh.uv;
		Vector3[] normals = mesh.normals;
		int num = triangles.Length;
		int num2 = vertices.Length;
		Vector3[] array = new Vector3[num2];
		Vector3[] array2 = new Vector3[num2];
		Vector4[] array3 = new Vector4[num2];
		for (long num3 = 0L; num3 < num; num3 += 3)
		{
			long num4 = triangles[num3];
			long num5 = triangles[num3 + 1];
			long num6 = triangles[num3 + 2];
			Vector3 vector = vertices[num4];
			Vector3 vector2 = vertices[num5];
			Vector3 vector3 = vertices[num6];
			Vector2 vector4 = uv[num4];
			Vector2 vector5 = uv[num5];
			Vector2 vector6 = uv[num6];
			float num7 = vector2.x - vector.x;
			float num8 = vector3.x - vector.x;
			float num9 = vector2.y - vector.y;
			float num10 = vector3.y - vector.y;
			float num11 = vector2.z - vector.z;
			float num12 = vector3.z - vector.z;
			float num13 = vector5.x - vector4.x;
			float num14 = vector6.x - vector4.x;
			float num15 = vector5.y - vector4.y;
			float num16 = vector6.y - vector4.y;
			float num17 = 1f / (num13 * num16 - num14 * num15);
			Vector3 vector7 = new Vector3((num16 * num7 - num15 * num8) * num17, (num16 * num9 - num15 * num10) * num17, (num16 * num11 - num15 * num12) * num17);
			Vector3 vector8 = new Vector3((num13 * num8 - num14 * num7) * num17, (num13 * num10 - num14 * num9) * num17, (num13 * num12 - num14 * num11) * num17);
			array[num4] += vector7;
			array[num5] += vector7;
			array[num6] += vector7;
			array2[num4] += vector8;
			array2[num5] += vector8;
			array2[num6] += vector8;
		}
		for (long num18 = 0L; num18 < num2; num18++)
		{
			Vector3 normal = normals[num18];
			Vector3 tangent = array[num18];
			Vector3.OrthoNormalize(ref normal, ref tangent);
			array3[num18].x = tangent.x;
			array3[num18].y = tangent.y;
			array3[num18].z = tangent.z;
			array3[num18].w = ((!(Vector3.Dot(Vector3.Cross(normal, tangent), array2[num18]) < 0f)) ? 1f : (-1f));
		}
		mesh.tangents = array3;
	}
}
