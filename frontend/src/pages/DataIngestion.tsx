import { useState } from 'react'
import { useQuery } from '@tanstack/react-query'
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '@/components/ui/card'
import { Button } from '@/components/ui/button'
import { uploadDataset, getDatasets } from '@/services/api'

export default function DataIngestion() {
  const [file, setFile] = useState<File | null>(null)
  const [datasetName, setDatasetName] = useState('')
  const [datasetType, setDatasetType] = useState('primes')
  const [uploading, setUploading] = useState(false)

  const { data: datasetsData, refetch } = useQuery({
    queryKey: ['datasets'],
    queryFn: getDatasets,
  })

  const handleUpload = async () => {
    if (!file || !datasetName) return

    setUploading(true)
    try {
      await uploadDataset(file, datasetName, datasetType)
      setFile(null)
      setDatasetName('')
      refetch()
      alert('Dataset téléversé avec succès!')
    } catch (error) {
      alert('Erreur lors du téléversement')
      console.error(error)
    } finally {
      setUploading(false)
    }
  }

  return (
    <div className="space-y-6">
      <div>
        <h2 className="text-3xl font-bold tracking-tight">Ingestion de données</h2>
        <p className="text-muted-foreground mt-2">
          Importez vos fichiers de primes et sinistres
        </p>
      </div>

      <Card>
        <CardHeader>
          <CardTitle>Téléverser un dataset</CardTitle>
          <CardDescription>
            Formats acceptés: CSV, Parquet, SAS (.sas7bdat)
          </CardDescription>
        </CardHeader>
        <CardContent className="space-y-4">
          <div>
            <label className="block text-sm font-medium mb-2">Nom du dataset</label>
            <input
              type="text"
              value={datasetName}
              onChange={(e) => setDatasetName(e.target.value)}
              className="w-full border rounded-md px-3 py-2"
              placeholder="Ex: Primes 2023"
            />
          </div>

          <div>
            <label className="block text-sm font-medium mb-2">Type de dataset</label>
            <select
              value={datasetType}
              onChange={(e) => setDatasetType(e.target.value)}
              className="w-full border rounded-md px-3 py-2"
            >
              <option value="primes">Primes / Expositions</option>
              <option value="sinistres">Sinistres</option>
            </select>
          </div>

          <div>
            <label className="block text-sm font-medium mb-2">Fichier</label>
            <input
              type="file"
              onChange={(e) => setFile(e.target.files?.[0] || null)}
              accept=".csv,.parquet,.sas7bdat"
              className="w-full"
            />
          </div>

          <Button
            onClick={handleUpload}
            disabled={!file || !datasetName || uploading}
            className="w-full"
          >
            {uploading ? 'Téléversement...' : 'Téléverser'}
          </Button>
        </CardContent>
      </Card>

      <Card>
        <CardHeader>
          <CardTitle>Datasets existants</CardTitle>
          <CardDescription>
            {datasetsData?.total || 0} dataset(s) disponible(s)
          </CardDescription>
        </CardHeader>
        <CardContent>
          <div className="space-y-2">
            {datasetsData?.datasets?.map((dataset: any) => (
              <div
                key={dataset.id}
                className="border rounded-md p-4 flex justify-between items-center"
              >
                <div>
                  <div className="font-medium">{dataset.name}</div>
                  <div className="text-sm text-muted-foreground">
                    {dataset.dataset_type} · {dataset.row_count?.toLocaleString()} lignes ·{' '}
                    {dataset.file_format}
                  </div>
                </div>
                <Button variant="outline" size="sm">
                  Voir
                </Button>
              </div>
            ))}
          </div>
        </CardContent>
      </Card>
    </div>
  )
}
